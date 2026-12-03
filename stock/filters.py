from django.db.models import fields, Q, Min, Max, Exists, OuterRef, Subquery, Case, When, Value, IntegerField
from django.db.models.fields import DateField
from django.forms.widgets import DateInput, TextInput
from django.http import QueryDict
import django_filters
from django_filters import DateFilter
from .models import *
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.utils.timezone import make_aware
from datetime import datetime, time
from .models import Maintenance
from .thai_search import user_name_q, text_similar_q
from .filter_suggest import SuggestInput


def similar_text_filter(field, suggest=False):
    #ช่องกรองข้อความที่ค้นได้หลายคำ และสะกดคล้ายก็เจอ (ส/ศ, ตัวสะกด, วรรณยุกต์) เช่น ชื่อผู้จำหน่าย
    #suggest=True: ช่องนี้มี dropdown ค่าที่เคยบันทึก (ดึงจาก field เดียวกัน)
    extra = {'widget': SuggestInput(field)} if suggest else {}
    return django_filters.CharFilter(method=lambda qs, name, value: qs.filter(text_similar_q(field, value)), **extra)


def cp_items(cp_qs):
    #ComparisonPriceItem.cp เป็น IntegerField (ไม่ใช่ FK) join จาก ComparisonPrice ตรงๆ ไม่ได้
    return ComparisonPriceItem.objects.filter(cp__in=cp_qs.values('id'))


def received_po_items():
    #รายการ PO (ที่ไม่ถูกยกเลิก) ของสินค้าในใบขอซื้อแถวนอก ที่ PO รับของแล้ว (is_receive หรือมีวันที่รับ)
    #ใช้แทน RequisitionItem.is_receive เพื่อให้สถานะตรงกับ PO และเอาวันที่รับมาแสดงได้
    return PurchaseOrderItem.objects.filter(
        Q(po__is_receive=True) | Q(po__receive_update__isnull=False),
        item=OuterRef('pk'), po__is_cancel=False)


def annotate_item_receive(queryset):
    #po_received = มี PO ที่รับของแล้วอย่างน้อย 1 ใบ, po_receive_date = วันที่รับล่าสุดจาก PO เหล่านั้น
    received = received_po_items()
    return queryset.annotate(
        po_received=Exists(received),
        po_receive_date=Subquery(
            received.filter(po__receive_update__isnull=False)
                    .order_by('-po__receive_update').values('po__receive_update')[:1]),
    )

class RequisitionFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    id = django_filters.NumberFilter(field_name="id", widget = TextInput(attrs={'size': 3 ,'class': 'numberinput' }))
    organizer =  django_filters.ModelChoiceFilter(field_name="organizer", queryset= User.objects.filter(groups__name='จัดซื้อ'))
    #ค้นจากชื่อหรือนามสกุล ได้หลายคำ และสะกดคล้ายก็เจอ (ส/ศ, ตัวสะกด, วรรณยุกต์)
    name = django_filters.CharFilter(method='filter_name', widget=SuggestInput('name', kind='user'))
    ref_no  = django_filters.CharFilter(field_name="ref_no", lookup_expr='icontains', widget=SuggestInput('ref_no'))

    class Meta:
        model = Requisition
        fields = ('id', 'name', 'section','created','urgency','organizer','chief_approve_user_name')
        #fields = ('id', 'name', 'section','created', 'chief_approve_status', 'supplies_approve_status')
        #ดึงทุก field
        # fields = '__all__'

    def filter_name(self, queryset, name, value):
        return queryset.filter(user_name_q('name__', value))

RequisitionFilter.base_filters['id'].label = 'รหัส'
RequisitionFilter.base_filters['ref_no'].label = 'รหัส'
RequisitionFilter.base_filters['name'].label = 'ชื่อผู้ตั้งเบิก'
RequisitionFilter.base_filters['section'].label = 'แผนก'
RequisitionFilter.base_filters['start_created'].label = 'วันที่ตั้งเบิก'
RequisitionFilter.base_filters['end_created'].label = 'ถึง'
RequisitionFilter.base_filters['urgency'].label = 'ความเร่งด่วน'
RequisitionFilter.base_filters['chief_approve_user_name'].label = 'หัวหน้างาน'
RequisitionFilter.base_filters['organizer'].label = 'ส่งให้เจ้าหน้าที่จัดซื้อ'

class PurchaseRequisitionFilter(django_filters.FilterSet):
    id = django_filters.NumberFilter(field_name="id", widget = TextInput(attrs={'size': 3 ,'class': 'numberinput' }))
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    purchase_user =  django_filters.ModelChoiceFilter(field_name="purchase_user", queryset= User.objects.filter(groups__name='หัวหน้างาน'))
    ref_no  = django_filters.CharFilter(field_name="ref_no", lookup_expr='icontains', widget=SuggestInput('ref_no'))
    #ค้นจากชื่อหรือนามสกุล ได้หลายคำ และสะกดคล้ายก็เจอ (ส/ศ, ตัวสะกด, วรรณยุกต์)
    requisition__name = django_filters.CharFilter(method='filter_requisition_name', widget=SuggestInput('requisition__name', kind='user'))
    organizer =  django_filters.ModelChoiceFilter(field_name="organizer", queryset= User.objects.filter(groups__name='จัดซื้อ'))
    #ช่องที่กรองจากรายการสินค้า (ใบหนึ่งมีหลายรายการ) ใช้ Exists แทนการ join ตรงๆ
    #ไม่งั้นใบที่มีหลายรายการตรงคำค้นจะขึ้นซ้ำในตาราง และจำนวนในแท็บ/การแบ่งหน้าเพี้ยน
    item_product_name = django_filters.CharFilter(
        method='filter_requisition_item',
        widget=SuggestInput('requisition__requisitionitem__product_name')
    )
    item_product_id = django_filters.CharFilter(
        method='filter_requisition_item',
        widget=SuggestInput('requisition__requisitionitem__product__id', label='requisition__requisitionitem__product__name')
    )
    item_machine = django_filters.CharFilter(
        method='filter_requisition_item',
        widget=SuggestInput('requisition__requisitionitem__machine')
    )
    item_rq_note = django_filters.CharFilter(
        field_name="requisition__note",
        lookup_expr='icontains', widget=SuggestInput('requisition__note', kind='note')
    )
    #สถานะสินค้า (ป้ายหน้าชื่อสินค้าในหน้าประวัติใบขอซื้อ) ได้ใบที่มีสินค้าสถานะนั้นอย่างน้อย 1 รายการ
    ITEM_STATUS_WAIT = 'wait'
    ITEM_STATUS_DOING = 'doing'
    ITEM_STATUS_RECEIVED = 'received'
    item_status = django_filters.ChoiceFilter(
        method='filter_item_status',
        choices=(
            (ITEM_STATUS_WAIT, 'ยังไม่ดำเนินการ'),
            (ITEM_STATUS_DOING, 'กำลังดำเนินการ'),
            (ITEM_STATUS_RECEIVED, 'รับสินค้าแล้ว'),
        ),
        empty_label='ทั้งหมด',
    )

    class Meta:
        model = PurchaseRequisition
        fields = ('id','requisition', 'requisition__name','requisition__section','requisition__urgency','created','purchase_user','purchase_status','approver_status', 'organizer')

    def filter_requisition_name(self, queryset, name, value):
        return queryset.filter(user_name_q('requisition__name__', value))

    REQUISITION_ITEM_LOOKUPS = {
        'item_product_name': 'product_name__icontains',
        'item_product_id': 'product__id__icontains',
        'item_machine': 'machine__icontains',
    }

    def filter_requisition_item(self, queryset, name, value):
        items = RequisitionItem.objects.filter(
            requisit=OuterRef('requisition_id'), **{self.REQUISITION_ITEM_LOOKUPS[name]: value})
        return queryset.filter(Exists(items))

    @classmethod
    def item_status_q(cls, value):
        #ต้องตรงกับเงื่อนไขป้ายใน history/viewPR.html (ใช้กับ queryset ที่ผ่าน annotate_item_receive แล้ว)
        #รับแล้วมาก่อน, quantity_used > 0 = กำลังดำเนินการ
        if value == cls.ITEM_STATUS_RECEIVED:
            return Q(po_received=True)
        if value == cls.ITEM_STATUS_DOING:
            return Q(po_received=False, quantity_used__gt=0)
        return Q(po_received=False) & (Q(quantity_used__isnull=True) | Q(quantity_used__lte=0))

    def filter_item_status(self, queryset, name, value):
        items = (RequisitionItem.objects.filter(requisit=OuterRef('requisition_id'))
                 .annotate(po_received=Exists(received_po_items()))
                 .filter(self.item_status_q(value)))
        return queryset.filter(Exists(items))

PurchaseRequisitionFilter.base_filters['id'].label = 'รหัสใบขอซื้อ'
PurchaseRequisitionFilter.base_filters['ref_no'].label = 'รหัสใบขอซื้อ'
PurchaseRequisitionFilter.base_filters['purchase_user'].label = 'ชื่อผู้ขอซื้อ'
PurchaseRequisitionFilter.base_filters['requisition'].label = 'รหัสใบขอเบิก'
PurchaseRequisitionFilter.base_filters['requisition__name'].label = 'ชื่อผู้ขอเบิก'
PurchaseRequisitionFilter.base_filters['requisition__section'].label = 'แผนก'
PurchaseRequisitionFilter.base_filters['requisition__urgency'].label = 'ความเร่งด่วน'
PurchaseRequisitionFilter.base_filters['purchase_status'].label = 'ผู้ขอซื้อ'
PurchaseRequisitionFilter.base_filters['approver_status'].label = 'ผู้อนุมัติ'
PurchaseRequisitionFilter.base_filters['start_created'].label = 'วันที่ขอซื้อ'
PurchaseRequisitionFilter.base_filters['end_created'].label = 'ถึง'
PurchaseRequisitionFilter.base_filters['organizer'].label = 'เจ้าหน้าที่จัดซื้อ'
PurchaseRequisitionFilter.base_filters['item_product_id'].label = 'รหัสสินค้า'
PurchaseRequisitionFilter.base_filters['item_product_name'].label = 'ชื่อสินค้า'
PurchaseRequisitionFilter.base_filters['item_machine'].label = 'ใช้ในระบบงาน(ใบเบิก)'
PurchaseRequisitionFilter.base_filters['item_rq_note'].label = 'หมายเหตุ/เหตุผล(ใบเบิก)'
PurchaseRequisitionFilter.base_filters['item_status'].label = 'สถานะสินค้า'


class PurchaseOrderFilter(django_filters.FilterSet):
    id = django_filters.NumberFilter(field_name="id", widget = TextInput(attrs={'size': 3 ,'class': 'numberinput' }))
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    distributor  = similar_text_filter("distributor__name", suggest=True)
    cp_ref_no = django_filters.CharFilter(field_name="cp__ref_no", lookup_expr='icontains', widget=SuggestInput('cp__ref_no'))
    pr_ref_no = django_filters.CharFilter(method='filter_pr_ref_no', widget=SuggestInput('purchaseorderitem__item__requisit__pr_ref_no'))

    #filter ที่กรองจากรายการสินค้าใน PO ใช้ method เดียวกัน เพื่อรวมเงื่อนไขไว้ใน .filter() เดียว
    #ถ้าแยก filter จะ join purchaseorderitem แยกกันทีละครั้ง ทำให้แต่ละเงื่อนไขไปตรงกับคนละรายการ
    #เช่น ราคาต่อหน่วย 100-200 จะได้ PO ที่มีรายการราคา 50 และ 500 ติดมาด้วย
    item_machine = django_filters.CharFilter(method='filter_po_item', widget=SuggestInput('purchaseorderitem__item__machine'))
    item_rq_note = django_filters.CharFilter(method='filter_po_item', widget=SuggestInput('purchaseorderitem__item__requisit__note', kind='note'))
    item_product_name = django_filters.CharFilter(method='filter_po_item', widget=SuggestInput('purchaseorderitem__item__product_name'))
    item_product_id = django_filters.CharFilter(method='filter_po_item', widget=SuggestInput('purchaseorderitem__item__product__id', label='purchaseorderitem__item__product__name'))
    item_product_id_from  = django_filters.CharFilter(method='filter_po_item', widget=SuggestInput('purchaseorderitem__item__product__id', label='purchaseorderitem__item__product__name'))
    item_product_id_to  = django_filters.CharFilter(method='filter_po_item', widget=SuggestInput('purchaseorderitem__item__product__id', label='purchaseorderitem__item__product__name'))
    unit_price_min  = django_filters.NumberFilter(method='filter_po_item')
    unit_price_max  = django_filters.NumberFilter(method='filter_po_item')
    category = django_filters.ModelChoiceFilter(method='filter_po_item', queryset= Category.objects.all())

    distri_id  = django_filters.CharFilter(field_name="distributor__id", lookup_expr='startswith', widget=SuggestInput('distributor__id', label='distributor__name'))
    ref_no  = django_filters.CharFilter(field_name="ref_no", lookup_expr='icontains', widget=SuggestInput('ref_no'))
    stockman_user = django_filters.ModelChoiceFilter(field_name="stockman_user", queryset= User.objects.filter(groups__name='จัดซื้อ'))
    amount_min  = django_filters.NumberFilter(field_name="amount", lookup_expr='gte')
    amount_max  = django_filters.NumberFilter(field_name="amount", lookup_expr='lte')

    #ชื่อ filter => lookup บน purchaseorderitem
    PO_ITEM_LOOKUPS = {
        'item_machine': 'purchaseorderitem__item__machine__icontains',
        'item_rq_note': 'purchaseorderitem__item__requisit__note__icontains',
        'item_product_name': 'purchaseorderitem__item__product_name__icontains',
        'item_product_id': 'purchaseorderitem__item__product__id__icontains',
        'item_product_id_from': 'purchaseorderitem__item__product_id__gte',
        'item_product_id_to': 'purchaseorderitem__item__product_id__lte',
        'unit_price_min': 'purchaseorderitem__unit_price__gte',
        'unit_price_max': 'purchaseorderitem__unit_price__lte',
        'category': 'purchaseorderitem__item__product__category',
    }

    class Meta:
        model = PurchaseOrder
        fields = ('id', 'credit','shipping','created','approver_status', 'stockman_user')

    def filter_po_item(self, queryset, name, value):
        #กรองครั้งเดียวตอนเจอ filter รายการสินค้าตัวแรก ตัวที่เหลือข้ามไป
        if getattr(self, '_po_item_filtered', False):
            return queryset
        self._po_item_filtered = True

        my_q = Q()
        for filter_name, lookup in self.PO_ITEM_LOOKUPS.items():
            filter_value = self.form.cleaned_data.get(filter_name)
            if filter_value not in (None, ''):
                my_q &= Q(**{lookup: filter_value})
        return queryset.filter(my_q)

    def filter_pr_ref_no(self, queryset, name, value):
        #PO หนึ่งใบอาจมีสินค้าจากหลายใบขอซื้อ แต่ po.pr เก็บไว้ใบเดียว จึงค้นจากใบขอซื้อของรายการสินค้าด้วย ให้ตรงกับที่หน้ารายงานแสดง
        return queryset.filter(
            Q(pr__ref_no__icontains = value) |
            Q(purchaseorderitem__item__requisit__pr_ref_no__icontains = value)
        )

PurchaseOrderFilter.base_filters['id'].label = 'รหัส'
PurchaseOrderFilter.base_filters['ref_no'].label = 'รหัส'
PurchaseOrderFilter.base_filters['distributor'].label = 'ชื่อผู้จำหน่าย'
PurchaseOrderFilter.base_filters['item_machine'].label = 'ใช้ในระบบงาน(ใบเบิก)'
PurchaseOrderFilter.base_filters['item_rq_note'].label = 'หมายเหตุ(ใบเบิก)'
PurchaseOrderFilter.base_filters['credit'].label = 'เครดิต'
PurchaseOrderFilter.base_filters['shipping'].label = 'ขนส่งโดย'
PurchaseOrderFilter.base_filters['start_created'].label = 'วันที่สั่งซื้อ'
PurchaseOrderFilter.base_filters['end_created'].label = 'ถึง'
PurchaseOrderFilter.base_filters['approver_status'].label = 'ผู้อนุมัติ'
PurchaseOrderFilter.base_filters['stockman_user'].label = 'ผู้สั่งสินค้า'
PurchaseOrderFilter.base_filters['amount_min'].label = 'ราคา'
PurchaseOrderFilter.base_filters['amount_max'].label = 'ถึง'
PurchaseOrderFilter.base_filters['item_product_id'].label = 'รหัสสินค้า'
PurchaseOrderFilter.base_filters['item_product_name'].label = 'ชื่อสินค้า'
PurchaseOrderFilter.base_filters['cp_ref_no'].label = 'รหัสใบเปรียบ'
PurchaseOrderFilter.base_filters['pr_ref_no'].label = 'รหัสใบขอซื้อ'
PurchaseOrderFilter.base_filters['item_product_id_from'].label = 'รหัสสินค้าจาก'
PurchaseOrderFilter.base_filters['item_product_id_to'].label = 'ถึง'
PurchaseOrderFilter.base_filters['unit_price_min'].label = 'ราคาต่อหน่วยจาก'
PurchaseOrderFilter.base_filters['unit_price_max'].label = 'ถึง'
PurchaseOrderFilter.base_filters['distri_id'].label = 'รหัสผู้จำหน่าย'
PurchaseOrderFilter.base_filters['category'].label = 'หมวดหมู่สินค้า'

class PurchaseOrderItemFilter(django_filters.FilterSet):
    item_product_id_from  = django_filters.CharFilter(field_name="item__product_id", lookup_expr='gte', widget=SuggestInput('item__product__id', label='item__product__name'))
    item_product_id_to  = django_filters.CharFilter(field_name="item__product_id", lookup_expr='lte', widget=SuggestInput('item__product__id', label='item__product__name'))
    item_product_name = django_filters.CharFilter(field_name="item__product_name", lookup_expr='icontains', widget=SuggestInput('item__product_name'))
    item_machine = django_filters.CharFilter(field_name="item__machine", lookup_expr='icontains', widget=SuggestInput('item__machine'))
    item_rq_note = django_filters.CharFilter(field_name="item__requisit__note", lookup_expr='icontains', widget=SuggestInput('item__requisit__note', kind='note'))
    start_created = django_filters.DateFilter(field_name = "po__created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "po__created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    distri_id  = django_filters.CharFilter(field_name="po__distributor__id", lookup_expr='startswith', widget=SuggestInput('po__distributor__id', label='po__distributor__name'))
    distributor  = similar_text_filter("po__distributor__name", suggest=True)
    stockman_user = django_filters.ModelChoiceFilter(field_name="po__stockman_user", queryset= User.objects.filter(groups__name='จัดซื้อ'))
    unit_price_min  = django_filters.NumberFilter(field_name="unit_price", lookup_expr='gte')
    unit_price_max  = django_filters.NumberFilter(field_name="unit_price", lookup_expr='lte')
    category = django_filters.ModelChoiceFilter(field_name="item__product__category__name", queryset= Category.objects.all())
    po_ref_no = django_filters.CharFilter(field_name="po__ref_no", lookup_expr='icontains', widget=SuggestInput('po__ref_no'))
    cp_ref_no = django_filters.CharFilter(field_name="po__cp__ref_no", lookup_expr='icontains', widget=SuggestInput('po__cp__ref_no'))
    #ค้นจากใบขอซื้อของรายการสินค้า (ตรงกับที่ตารางแสดง) ไม่ใช่ po.pr เพราะ PO ที่สร้างจากใบเปรียบไม่มี po.pr และ PO หนึ่งใบมีสินค้าจากหลายใบขอซื้อได้
    pr_ref_no = django_filters.CharFilter(field_name="item__requisit__pr_ref_no", lookup_expr='icontains', widget=SuggestInput('item__requisit__pr_ref_no'))

    class Meta:
        model = PurchaseOrderItem
        fields = ('item__product_id', 'item__product_name','po__created','po__distributor__name','po__stockman_user', 'unit_price', 'item__product__category__name', 'po_ref_no')

PurchaseOrderItemFilter.base_filters['item_product_id_from'].label = 'รหัสสินค้าจาก'
PurchaseOrderItemFilter.base_filters['item_product_id_to'].label = 'ถึง'
PurchaseOrderItemFilter.base_filters['item_product_name'].label = 'ชื่อสินค้า'
PurchaseOrderItemFilter.base_filters['item_machine'].label = 'ใช้ในระบบงาน(ใบเบิก)'
PurchaseOrderItemFilter.base_filters['item_rq_note'].label = 'หมายเหตุ(ใบเบิก)'
PurchaseOrderItemFilter.base_filters['start_created'].label = 'วันที่สั่งซื้อ'
PurchaseOrderItemFilter.base_filters['end_created'].label = 'ถึง'
PurchaseOrderItemFilter.base_filters['distri_id'].label = 'รหัสผู้จำหน่าย'
PurchaseOrderItemFilter.base_filters['distributor'].label = 'ชื่อผู้จำหน่าย'
PurchaseOrderItemFilter.base_filters['stockman_user'].label = 'ผู้สั่งสินค้า'
PurchaseOrderItemFilter.base_filters['unit_price_min'].label = 'ราคาต่อหน่วยจาก'
PurchaseOrderItemFilter.base_filters['unit_price_max'].label = 'ถึง'
PurchaseOrderItemFilter.base_filters['category'].label = 'หมวดหมู่สินค้า'
PurchaseOrderItemFilter.base_filters['po_ref_no'].label = 'เลขที่ใบสั่ง'
PurchaseOrderItemFilter.base_filters['cp_ref_no'].label = 'รหัสใบเปรียบ'
PurchaseOrderItemFilter.base_filters['pr_ref_no'].label = 'รหัสใบขอซื้อ'

class ComparisonPriceFilter(django_filters.FilterSet):
    id = django_filters.NumberFilter(field_name="id", widget = TextInput(attrs={'size': 3 ,'class': 'numberinput' }))
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    organizer =  django_filters.ModelChoiceFilter(field_name="organizer", queryset= User.objects.filter(groups__name='จัดซื้อ'))
    select_bidder  = similar_text_filter("select_bidder__name", suggest=True)
    #ผู้จำหน่ายที่อยู่ในใบเปรียบ (ทุกร้านที่นำมาเทียบ ไม่ใช่เฉพาะร้านที่เลือก)
    distributor  = similar_text_filter("comparisonpricedistributor__distributor__name", suggest=True)
    ref_no  = django_filters.CharFilter(field_name="ref_no", lookup_expr='icontains', widget=SuggestInput('ref_no'))
    unit_price_min = django_filters.NumberFilter(method='filter_price_min')
    unit_price_max = django_filters.NumberFilter(method='filter_price_max')
    # Filter จาก Product.name
    item_product_name = django_filters.CharFilter(
        method='filter_item_product_name', widget=SuggestInput('item__product__name', source=cp_items)
    )

    # ถ้าจะ filter จาก Product.id
    item_product_id = django_filters.CharFilter(
        method='filter_item_product_id', widget=SuggestInput('item__product__id', label='item__product__name', source=cp_items)
    )

    pr_ref_no = django_filters.CharFilter(
        method='filter_pr_ref_no', widget=SuggestInput('item__requisit__pr_ref_no', source=cp_items)
    )

    class Meta:
        model = ComparisonPrice
        fields = ('id','organizer','created','approver_status','examiner_status')
        filter_overrides = {
                    models.CharField: {
                        'filter_class': django_filters.CharFilter,
                        'extra': lambda f: {
                            'lookup_expr': 'icontains',
                        },
                    },
                }
    def filter_price_min(self, queryset, name, value):
        return queryset.annotate(
            amount_min=Min('comparisonpricedistributor__amount')
        ).filter(amount_min__gte=value)

    def filter_price_max(self, queryset, name, value):
        return queryset.annotate(
            amount_max=Max('comparisonpricedistributor__amount')
        ).filter(amount_max__lte=value)
    
    def filter_item_product_name(self, queryset, name, value):

        subquery = ComparisonPriceItem.objects.filter(
            cp=OuterRef('id'),
            item__product__name__icontains=value
        )

        return queryset.annotate(
            has_product=Exists(subquery)
        ).filter(has_product=True)

    def filter_item_product_id(self, queryset, name, value):

        subquery = ComparisonPriceItem.objects.filter(
            cp=OuterRef('id'),
            item__product__id__icontains=value
        )

        return queryset.annotate(
            has_product_id=Exists(subquery)
        ).filter(has_product_id=True)
    
    def filter_pr_ref_no(self, queryset, name, value):

        subquery = ComparisonPriceItem.objects.filter(
            cp=OuterRef('id'),
            item__requisit__pr_ref_no__icontains=value
        )

        return queryset.annotate(
            has_pr=Exists(subquery)
        ).filter(has_pr=True)


    # -------------------------------------------------
    # ป้องกันข้อมูลซ้ำ
    # -------------------------------------------------
    @property
    def qs(self):
        return super().qs.distinct()

ComparisonPriceFilter.base_filters['id'].label = 'รหัส'
ComparisonPriceFilter.base_filters['ref_no'].label = 'รหัส'
ComparisonPriceFilter.base_filters['organizer'].label = 'ผู้จัดทำ'
ComparisonPriceFilter.base_filters['start_created'].label = 'วันที่สร้าง'
ComparisonPriceFilter.base_filters['end_created'].label = 'ถึง'
ComparisonPriceFilter.base_filters['approver_status'].label = 'ผู้อนุมัติ'
ComparisonPriceFilter.base_filters['examiner_status'].label = 'ผู้ตรวจสอบ'
ComparisonPriceFilter.base_filters['select_bidder'].label = 'ร้านที่เลือก'
ComparisonPriceFilter.base_filters['distributor'].label = 'ผู้จำหน่าย'
ComparisonPriceFilter.base_filters['unit_price_min'].label = 'ราคาจาก'
ComparisonPriceFilter.base_filters['unit_price_max'].label = 'ถึงราคา'
ComparisonPriceFilter.base_filters['item_product_id'].label = 'รหัสสินค้า'
ComparisonPriceFilter.base_filters['item_product_name'].label = 'ชื่อสินค้า'
ComparisonPriceFilter.base_filters['pr_ref_no'].label = 'รหัสใบขอซื้อ'

class ReceiveFilter(django_filters.FilterSet):
    id = django_filters.NumberFilter(field_name="id", widget = TextInput(attrs={'size': 3 ,'class': 'numberinput' }))
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = Receive
        fields = ('id','ref_no','po__ref_no','po__distributor', 'po__credit','po__shipping','created')

ReceiveFilter.base_filters['id'].label = 'รหัส'
ReceiveFilter.base_filters['ref_no'].label = 'รหัส'
ReceiveFilter.base_filters['po__ref_no'].label = 'รหัสใบสั่งซื้อ/ใบสั่งจ้าง'
ReceiveFilter.base_filters['start_created'].label = 'วันที่รับเข้า'
ReceiveFilter.base_filters['end_created'].label = 'ถึง'
ReceiveFilter.base_filters['po__distributor'].label = 'ผู้จำหน่าย'
ReceiveFilter.base_filters['po__credit'].label = 'เครดิต'

class RateDistributorFilter(django_filters.FilterSet):
    start_created = django_filters.DateFilter(field_name = "po__created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "po__created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    distributor_id_from  = django_filters.CharFilter(field_name="distributor__id", lookup_expr='gte')
    distributor_id_to  = django_filters.CharFilter(field_name="distributor__id", lookup_expr='lte')
    distributor  = similar_text_filter("distributor__name")
    organizer_user = django_filters.ModelChoiceFilter(field_name="organizer_user", queryset= User.objects.filter(groups__name='จัดซื้อ'))

    class Meta:
        model = RateDistributor
        fields = ('po__created', 'distributor_id_from','distributor__name','organizer_user',)

RateDistributorFilter.base_filters['start_created'].label = 'วันที่ประเมิน'
RateDistributorFilter.base_filters['end_created'].label = 'ถึง'
RateDistributorFilter.base_filters['distributor_id_from'].label = 'รหัสผู้จำหน่าย'
RateDistributorFilter.base_filters['distributor_id_to'].label = 'ถึง'
RateDistributorFilter.base_filters['distributor'].label = 'ชื่อผู้จำหน่าย'
RateDistributorFilter.base_filters['organizer_user'].label = 'ผู้ประเมิน'


class DistributorFilter(django_filters.FilterSet):
    #กรอกแค่ช่องรหัส (หน้าผู้จัดจำหน่ายในระบบมีช่องเดียว): ได้รหัสที่มีค่านั้นอยู่ตรงไหนก็ได้ เช่น 06อ / 099
    #  รหัสที่ขึ้นต้นด้วยค่านั้นขึ้นก่อน ที่เจอกลางหรือท้ายรหัสต่อท้าย
    #กรอก "ถึง" ด้วย (หน้าประเมินร้านค้า viewRD / ลิงก์ from=X&to=X จากหน้าอื่น): เป็นช่วงรหัส >= from และ <= to เหมือนเดิม
    distributor_id_from  = django_filters.CharFilter(
        method='filter_id_from',
        widget=TextInput(attrs={'placeholder': 'พิมพ์รหัสหรือบางส่วน เช่น 06อ หรือ 099', 'autocomplete': 'off'}),
    )
    distributor_id_to  = django_filters.CharFilter(field_name="id", lookup_expr='lte')
    distributor  = similar_text_filter("name")

    class Meta:
        model = Distributor
        fields = ('distributor_id_from', 'distributor_id_to','distributor',)

    def filter_id_from(self, qs, name, value):
        value = value.strip()
        if not value:
            return qs
        if (self.data.get('distributor_id_to') or '').strip():
            return qs.filter(id__gte=value)
        prefix_first = Case(When(id__istartswith=value, then=Value(0)), default=Value(1), output_field=IntegerField())
        return qs.filter(id__icontains=value).order_by(prefix_first, *qs.query.order_by)

DistributorFilter.base_filters['distributor_id_from'].label = 'รหัสผู้จำหน่าย'
DistributorFilter.base_filters['distributor_id_to'].label = 'ถึง'
DistributorFilter.base_filters['distributor'].label = 'ชื่อผู้จำหน่าย'

class InvoidFilter(django_filters.FilterSet):
    ref_no  = django_filters.CharFilter(field_name="ref_no", lookup_expr='icontains')
    bring_name = django_filters.CharFilter(field_name="bring_name__first_name", lookup_expr='icontains')
    payer_name = django_filters.ModelChoiceFilter(field_name="payer_name", queryset= User.objects.filter(groups__name='พัสดุ'))
    car = django_filters.ModelChoiceFilter(field_name="car", queryset= BaseCar.objects.filter().all())
    expense_dept = django_filters.ModelChoiceFilter(field_name="expense_dept", queryset= BaseExpenseDepartment.objects.filter().all())
    start_created = django_filters.DateFilter(field_name = "created", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "created", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = PurchaseOrder
        fields = ('ref_no', 'bring_name','payer_name','car','expense_dept', 'created')

InvoidFilter.base_filters['ref_no'].label = 'รหัส'
InvoidFilter.base_filters['bring_name'].label = 'ผู้เบิก'
InvoidFilter.base_filters['payer_name'].label = 'ผู้จ่าย'
InvoidFilter.base_filters['expense_dept'].label = 'แผนกค่าใช้จ่าย'
InvoidFilter.base_filters['start_created'].label = 'วันที่จ่าย'
InvoidFilter.base_filters['end_created'].label = 'ถึง'

CAR_STATE_CHOICES = (
    ('สามารถทำการเคลื่อนย้ายได้', 'สามารถทำการเคลื่อนย้ายได้'),
    ('ไม่สามารถทำการเคลื่อนย้ายได้', 'ไม่สามารถทำการเคลื่อนย้ายได้'),
)

LC_CHOICES =( 
    ("ซ่อมเอง", "ซ่อมเอง"), 
    ("ส่งซ่อมนอก", "ส่งซ่อมนอก"),
)

class MaintenanceFilter(django_filters.FilterSet):
    ref_no  = django_filters.CharFilter(field_name="ref_no", lookup_expr='icontains')
    start_created = django_filters.DateFilter(
        field_name='created',
        method='filter_start_created',
        widget=DateInput(attrs={'type': 'date'})
    )
    end_created = django_filters.DateFilter(
        field_name='created',
        method='filter_end_created',
        widget=DateInput(attrs={'type': 'date'})
    )
    car = django_filters.CharFilter(method='filter_car')
    name = django_filters.CharFilter(field_name="name", lookup_expr='icontains')
    broke_type = django_filters.CharFilter(field_name="broke_type", lookup_expr='icontains')
    car_state = django_filters.ChoiceFilter(choices=CAR_STATE_CHOICES)
    repair_type = django_filters.CharFilter(field_name="repair_type", lookup_expr='icontains')
    location = django_filters.ChoiceFilter(choices=LC_CHOICES)
    ma_type = django_filters.ModelChoiceFilter(field_name="ma_type", queryset= BaseMAType.objects.filter().all())
    repair_type = django_filters.ModelChoiceFilter(field_name="repair_type", queryset= BaseRepairType.objects.filter().all())
 
    class Meta:
        model = Maintenance
        fields = ('ref_no', 'created', 'car', 'name', 'broke_type', 'car_state', 'repair_type', 'location')

    def filter_start_created(self, queryset, name, value):
        #Convert it into an aware datetime at 00:00:00.
        aware_datetime = make_aware(datetime.combine(value, time.min))
        return queryset.filter(**{name + '__gte': aware_datetime})

    def filter_end_created(self, queryset, name, value):
        #Convert date into an aware datetime at 23:59:59.
        aware_datetime = make_aware(datetime.combine(value, time.max))
        return queryset.filter(**{name + '__lte': aware_datetime})
    
    def filter_car(self, queryset, name, value):
        return queryset.filter(
            Q(car__name__icontains=value) |
            Q(car__code__icontains=value)
        )

MaintenanceFilter.base_filters['ref_no'].label = 'รหัส'
MaintenanceFilter.base_filters['start_created'].label = 'วันที่แจ้งซ่อม'
MaintenanceFilter.base_filters['end_created'].label = 'ถึง'
MaintenanceFilter.base_filters['car'].label = 'ทะเบียนรถ'
MaintenanceFilter.base_filters['name'].label = 'ชื่อผู้แจ้งซ่อม'
MaintenanceFilter.base_filters['broke_type'].label = 'อาการเสีย'
MaintenanceFilter.base_filters['car_state'].label = 'สภาพรถ'
MaintenanceFilter.base_filters['repair_type'].label = 'ประเภทการซ่อม'
MaintenanceFilter.base_filters['location'].label = 'สถานที่ซ่อม'
MaintenanceFilter.base_filters['ma_type'].label = 'ประเภทใบแจ้งซ่อม'
MaintenanceFilter.base_filters['repair_type'].label = 'ประเภทการซ่อม'

class ExOESTNHFilter(django_filters.FilterSet):
    docnum  = django_filters.CharFilter(field_name="docnum", lookup_expr='icontains')
    remark = django_filters.CharFilter(field_name="remark", lookup_expr='icontains')
    start_created = django_filters.DateFilter(field_name = "docdat", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "docdat", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))
    depcod =  django_filters.CharFilter(field_name="depcod", label='exp รหัสแผนกคชจ.')
    depname = django_filters.CharFilter(method='filter_by_depname', label='แผนกคชจ.')
    note2 = django_filters.CharFilter(method='filter_by_repair', label='ประเภทการซ่อม')
    note3 = django_filters.CharFilter(field_name="note3", label='เลขที่ใบแจ้งซ่อม')

    def filter_by_depname(self, queryset, name, value):
        matching_depcodes = list(
            BaseExpenseDepartment.objects.filter(name__icontains=value).values_list('id', flat=True)
        )
        return queryset.filter(depcod__in=matching_depcodes)
    
    def filter_by_repair(self, queryset, name, value): 
        matching_note2 = list(
            BaseRepairType.objects.filter(name__icontains=value).values_list('id', flat=True)
        )
        return queryset.filter(note2__in=matching_note2)

    class Meta:
        model = ExOESTNH
        fields = ['docnum', 'remark','docdat']

ExOESTNHFilter.base_filters['docnum'].label = 'รหัส'
ExOESTNHFilter.base_filters['remark'].label = 'หมายเหตุ'
ExOESTNHFilter.base_filters['start_created'].label = 'วันที่จ่าย'
ExOESTNHFilter.base_filters['end_created'].label = 'ถึง'
ExOESTNHFilter.base_filters['note3'].label = 'เลขที่ใบแจ้งซ่อม'

class ExOEINVHFilter(django_filters.FilterSet):
    docnum  = django_filters.CharFilter(field_name="docnum", lookup_expr='icontains')
    cuscod = django_filters.CharFilter(field_name="cuscod", lookup_expr='icontains')
    cusnam = django_filters.CharFilter(field_name="cusnam", lookup_expr='icontains')
    start_created = django_filters.DateFilter(field_name = "docdate", lookup_expr='gte', widget=DateInput(attrs={'type':'date'}))
    end_created = django_filters.DateFilter(field_name = "docdate", lookup_expr='lte', widget=DateInput(attrs={'type':'date'}))

    class Meta:
        model = ExOEINVH
        fields = ('docnum', 'cuscod', 'docdate')

ExOEINVHFilter.base_filters['docnum'].label = 'รหัส'
ExOEINVHFilter.base_filters['cuscod'].label = 'รหัสลูกค้า'
ExOEINVHFilter.base_filters['cusnam'].label = 'ชื่อลูกค้า'
ExOEINVHFilter.base_filters['start_created'].label = 'วันที่จ่าย'
ExOEINVHFilter.base_filters['end_created'].label = 'ถึง'

class CarLogbookFilter(django_filters.FilterSet):
    ref_no  = django_filters.CharFilter(field_name="ref_no", lookup_expr='icontains')
    start_created = django_filters.DateFilter(
        field_name='created',
        method='filter_start_created',
        widget=DateInput(attrs={'type': 'date'})
    )
    end_created = django_filters.DateFilter(
        field_name='created',
        method='filter_end_created',
        widget=DateInput(attrs={'type': 'date'})
    )
    car = django_filters.CharFilter(method='filter_car')
    name = django_filters.CharFilter(field_name="name__first_name", lookup_expr='icontains')
 
    class Meta:
        model = CarLogbook
        fields = ('ref_no', 'created', 'car', 'name')

    def filter_start_created(self, queryset, name, value):
        return queryset.filter(**{name + '__gte': value})

    def filter_end_created(self, queryset, name, value):
        return queryset.filter(**{name + '__lte': value})
    
    def filter_car(self, queryset, name, value):
        return queryset.filter(
            Q(car__name__icontains=value) |
            Q(car__code__icontains=value)
        )

CarLogbookFilter.base_filters['ref_no'].label = 'รหัส'
CarLogbookFilter.base_filters['start_created'].label = 'วันที่ใช้รถ'
CarLogbookFilter.base_filters['end_created'].label = 'ถึง'
CarLogbookFilter.base_filters['car'].label = 'ทะเบียนรถ'
CarLogbookFilter.base_filters['name'].label = 'ชื่อผู้ใช้รถ'


ALL_DETAILS_YEAR_SCOPE_DEFAULT = 'last_3_years'
ALL_DETAILS_YEAR_SCOPE_ALL = 'all'
ALL_DETAILS_YEAR_SCOPE_SPAN = 3       # 'last_3_years' = this year + 2 previous
ALL_DETAILS_YEAR_SCOPE_MAX_YEARS = 10  # cap on the per-year options offered


def all_details_year_scope_choices():
    """Year-scope options for the all-details report.

    The per-year options run from the current year back to the earliest
    requisition on record (one cheap Min() query), capped at
    ALL_DETAILS_YEAR_SCOPE_MAX_YEARS so an old/dirty row cannot produce a
    hundred-entry dropdown."""
    current_year = timezone.now().year
    earliest = Requisition.objects.aggregate(first=Min('created'))['first']
    earliest_year = earliest.year if earliest else current_year
    earliest_year = max(
        min(earliest_year, current_year),
        current_year - ALL_DETAILS_YEAR_SCOPE_MAX_YEARS + 1,
    )
    choices = [(ALL_DETAILS_YEAR_SCOPE_DEFAULT, '3 ปีล่าสุด')]
    choices += [(str(y), str(y)) for y in range(current_year, earliest_year - 1, -1)]
    choices.append((ALL_DETAILS_YEAR_SCOPE_ALL, 'ทุกปี'))
    return choices


class AllDetailsFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method='filter_search')
    year_scope = django_filters.ChoiceFilter(
        method='filter_year_scope', choices=(), empty_label=None)
    stage = django_filters.ChoiceFilter(
        method='filter_stage',
        choices=(
            ('RQ', 'ใบขอเบิก'),
            ('PR', 'ใบขอซื้อ'),
            ('CP', 'ใบเปรียบเทียบ'),
            ('PO', 'ใบสั่งซื้อ/ใบสั่งจ้าง'),
        ),
    )

    class Meta:
        model = RequisitionItem
        fields = []

    def __init__(self, data=None, *args, **kwargs):
        # The report defaults to the current year, so the filterset is always
        # bound: an absent -- or unusable -- year_scope falls back to the
        # default instead of erroring out or silently dropping the scope.
        data = data.copy() if data is not None else QueryDict(mutable=True)
        choices = all_details_year_scope_choices()
        if data.get('year_scope') not in {value for value, _ in choices}:
            data['year_scope'] = str(timezone.now().year)
        super().__init__(data, *args, **kwargs)
        self.filters['year_scope'].extra['choices'] = choices

    def filter_year_scope(self, queryset, name, value):
        """Restrict to the requisition's creation year, at the database level."""
        if value == ALL_DETAILS_YEAR_SCOPE_ALL:
            return queryset
        if value == ALL_DETAILS_YEAR_SCOPE_DEFAULT:
            current_year = timezone.now().year
            return queryset.filter(
                requisit__created__year__gte=current_year - (ALL_DETAILS_YEAR_SCOPE_SPAN - 1),
                requisit__created__year__lte=current_year,
            )
        return queryset.filter(requisit__created__year=int(value))

    def filter_search(self, queryset, name, value):
        if not value:
            return queryset
        # Forward-FK / local-column branches: a plain OR is safe here because
        # every hop is to-one (single join, no row fan-out).
        local_q = (
            Q(requisit__ref_no__icontains=value)
            | Q(requisit__ma_ref_no__icontains=value)
            | Q(requisit__pr_ref_no__icontains=value)
            | Q(product_name__icontains=value)
            | Q(product__id__icontains=value)
            | Q(machine__icontains=value)
            | Q(description__icontains=value)
            | Q(requisit__note__icontains=value)
            | Q(requisit__name__first_name__icontains=value)
            | Q(requisit__name__last_name__icontains=value)
        )
        # Reverse-relation branches (comparison items / PO items): fold into
        # EXISTS subqueries instead of LEFT JOINs. Previously these joins made
        # the base queryset emit one row per comparison-item x PO-item, which
        # forced SELECT DISTINCT + a filesort over the exploded join and was
        # then re-run ~12x per request (paginator count + every dashboard
        # aggregate). The EXISTS form returns the identical set of rows.
        cpi_match = ComparisonPriceItem.objects.filter(
            Q(bidder__cp__ref_no__icontains=value)
            | Q(cp__in=ComparisonPrice.objects
                .filter(ref_no__icontains=value).values('id'))
            | Q(bidder__distributor__name__icontains=value),
            item=OuterRef('pk'),
        )
        poi_match = PurchaseOrderItem.objects.filter(
            Q(po__ref_no__icontains=value)
            | Q(po__cp__ref_no__icontains=value)
            | Q(po__pr__ref_no__icontains=value)
            | Q(po__distributor__name__icontains=value),
            item=OuterRef('pk'),
        )
        return queryset.filter(
            local_q | Q(Exists(cpi_match)) | Q(Exists(poi_match))
        ).distinct()

    def filter_stage(self, queryset, name, value):
        """Match the row's *deepest* reached stage, mirroring _all_details_rows:
        cancelled PurchaseOrder / ComparisonPrice do not count."""
        active_cp = ComparisonPrice.objects.filter(is_cancel=False).values('id')
        # EXISTS subqueries rather than reverse-relation JOINs + DISTINCT: same
        # membership test, no row fan-out.
        has_po = Q(Exists(PurchaseOrderItem.objects.filter(
            item=OuterRef('pk'), po__is_cancel=False)))
        has_cp = Q(Exists(ComparisonPriceItem.objects.filter(
            item=OuterRef('pk'), cp__in=active_cp)))
        has_pr = Q(Exists(PurchaseRequisition.objects.filter(
            requisition=OuterRef('requisit_id'))))
        if value == 'PO':
            return queryset.filter(has_po)
        if value == 'CP':
            return queryset.filter(has_cp).exclude(has_po)
        if value == 'PR':
            return queryset.filter(has_pr).exclude(has_cp).exclude(has_po)
        if value == 'RQ':
            return queryset.exclude(has_pr).exclude(has_cp).exclude(has_po)
        return queryset


AllDetailsFilter.base_filters['search'].label = 'ค้นหา (ใบขอเบิก/ขอซื้อ/เปรียบเทียบ/สั่งซื้อ/สินค้า/ร้านค้า)'
AllDetailsFilter.base_filters['stage'].label = 'ขั้นตอนล่าสุด'
AllDetailsFilter.base_filters['year_scope'].label = 'ช่วงปีที่ขอเบิก'
