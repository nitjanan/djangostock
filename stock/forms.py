import os
from django.contrib.auth import models
from django.contrib.auth.models import User
from django import forms
from django.db.models import fields
from django.db import models
from django.db.models.fields.related import ManyToManyField
from django.forms import fields, widgets, CheckboxSelectMultiple
from django.contrib.auth.forms import UserCreationForm
import json
from stock.models import  BaseUrgency, Distributor, PurchaseOrder, PurchaseOrderItem, PurchaseRequisition, Requisition, RequisitionItem, PurchaseRequisition,UserProfile,ComparisonPrice, ComparisonPriceItem, ComparisonPriceDistributor, Receive, ReceiveItem, BaseVisible, BranchCompanyBaseAdress, BaseAddress, PositionBasePermission, RateDistributor, Product, BasePOType, BaseRequisitionType, BaseExpenseDepartment, BaseRepairType, BaseCar, BaseBrokeType, BaseExpenses, BaseAgency, BaseCar, Maintenance, CarLogbook, BaseJobCarDep, BaseOrigSta, DistributorRule, DistributorRuleGroup
from django.utils.translation import gettext_lazy as _
from django.forms import (formset_factory, modelformset_factory, inlineformset_factory)
from django.forms.widgets import ClearableFileInput
import string
from django.db.models import Q
from django_select2.forms import Select2Widget

def address_company_queryset(branch_company_code):
    """BaseAddress choices registered to a single branch company code.

    ``branch_company_code`` may be a ``BaseBranchCompany`` instance (its
    ``__str__`` is the code) or the code string itself. When no usable code is
    given the queryset is empty on purpose, so the ``address_company`` dropdown
    never falls back to exposing every address in the system.
    """
    if not branch_company_code:
        return BaseAddress.objects.none()
    address_ids = BranchCompanyBaseAdress.objects.filter(
        branch_company__code=branch_company_code
    ).values_list('address_id', flat=True)
    return BaseAddress.objects.filter(id__in=address_ids)


def po_approver_user_queryset(branch_company_code, include_user=None):
    """User choices for the PO approver dropdown of a single branch company.

    สิทธิการอนุมัติใบสั่งซื้อยึดจาก ``PositionBasePermission`` ที่มี
    ``base_permission`` เป็น CAAPO (id 4) และผูกกับบริษัทนั้น ไม่ได้ยึดจากกลุ่ม
    ``ผู้อนุมัติ`` อีกต่อไป ถ้าไม่มีรหัสบริษัทที่ใช้ได้ queryset จะว่างโดยตั้งใจ
    เพื่อไม่ให้ dropdown หลุดไปแสดงผู้ใช้ของบริษัทอื่น

    ``include_user`` คือผู้อนุมัติที่ถูกกำหนดมาแล้วของใบสั่งซื้อนั้น (เช่นผู้อนุมัติ
    ที่ดึงมาจากใบเปรียบเทียบราคา หรือผู้อนุมัติเดิมของใบที่กำลังแก้ไข) ต้องคงไว้
    ใน queryset เสมอ ไม่งั้นค่าที่มีอยู่จะตกหล่นกลายเป็นว่าง ตอน validate/แสดงผล
    รับได้ทั้ง ``User`` และ pk
    """
    code = str(branch_company_code) if branch_company_code else None
    if code:
        position_ids = PositionBasePermission.objects.filter(
            base_permission__codename='CAAPO',
            branch_company__code=code,
        ).values_list('position_id', flat=True)
        permitted = Q(userprofile__position__in=position_ids, userprofile__branch_company__code=code)
    else:
        permitted = Q(pk__in=[])

    include_user_id = getattr(include_user, 'pk', include_user)
    if include_user_id:
        permitted = permitted | Q(pk=include_user_id)

    return User.objects.filter(permitted).distinct()


class MyClearableFileInput(ClearableFileInput):
    """ช่องแนบไฟล์แบบแถวเดียว: ชื่อไฟล์ปัจจุบัน (คลิกดาวน์โหลด) | เลือก/เปลี่ยนไฟล์ | ลบ, ลากไฟล์มาวางได้
    หน้าตาและสคริปต์อยู่ใน stock/templates/widgets/compact_file.html (ใช้ร่วมทุกหน้า)"""
    template_name = 'widgets/compact_file.html'
    initial_text = 'ไฟล์ปัจจุบัน'
    input_text = 'เปลี่ยนไฟล์'
    clear_checkbox_label = 'ลบไฟล์'
    max_upload_size = 5242880  # ตรงกับ ContentTypeRestrictedFileField ทุกช่องที่ใช้ widget นี้

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        file_name = getattr(context['widget'].get('value'), 'name', '') or ''
        context['widget']['file_name'] = os.path.basename(file_name)
        context['widget']['max_upload_size'] = self.max_upload_size
        return context


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=100, required=True, label='ชื่อจริง') # required=True คือบังคับให้กรอกทุกครั้ง
    last_name = forms.CharField(max_length=100, required=True, label='นามสกุล')
    email = forms.EmailField(max_length=250, help_text='example@gmail.com') #help_text='example@gmail.com' ข้อความตัวอย่างใน textbox

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username','email', 'password1', 'password2', 'is_superuser','is_staff') #สร้าง auto อ้างอิงจากฟิลด์ใน db 

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('position','department')

class RequisitionForm(forms.ModelForm):
    def __init__(self,request,*args,**kwargs):
        super (RequisitionForm,self).__init__(*args,**kwargs)
        #เปลี่ยนการจัดกลุ่มเป็นแบบอื่นเพราะมีเคสที่ใช้เงื่อนไขนี้ไม่ได้
        #self.fields['name'] = forms.ModelChoiceField(label='ชื่อผู้ขอตั้งเบิก', queryset= User.objects.filter(userprofile__branch_company__code = request.session.get('company_code', 'ALL')))
        #self.fields['chief_approve_user_name'] = forms.ModelChoiceField(label='หัวหน้างาน', queryset= User.objects.filter(groups__name='หัวหน้างาน', userprofile__branch_company__code = request.session.get('company_code', 'ALL')))
        #self.fields['organizer'] = forms.ModelChoiceField(label='ส่งให้เจ้าหน้าที่จัดซื้อ', queryset= User.objects.filter(groups__name='จัดซื้อ', userprofile__branch_company__code = request.session.get('company_code', 'ALL')))
        
        #เปลี่ยนเป็นการค้นหาชื่อแทน
        # self.fields['name'] = forms.ModelChoiceField(label='ชื่อผู้ขอตั้งเบิก', queryset= User.objects.all())
        # self.fields['chief_approve_user_name'] = forms.ModelChoiceField(label='หัวหน้างาน', queryset= User.objects.filter(groups__name='หัวหน้างาน'))
        # self.fields['organizer'] = forms.ModelChoiceField(label='ส่งให้เจ้าหน้าที่จัดซื้อ', queryset= User.objects.filter(groups__name='จัดซื้อ', userprofile__branch_company__code = request.session.get('company_code', 'ALL')))

    name = forms.ModelChoiceField(
        queryset = User.objects.all(),
        label='ชื่อผู้ขอตั้งเบิก',
        required=True
    )

    chief_approve_user_name = forms.ModelChoiceField(
        queryset = User.objects.filter(groups__name='หัวหน้างาน'),
        label='หัวหน้างาน',
        required=True
    )

    rq_type = forms.ModelChoiceField(
        queryset=BaseRequisitionType.objects.filter(~Q(id = 4)),
        widget=forms.Select(attrs={'class': 'is-valid'}),
        label='ประเภทใบขอเบิก',
        required=True
    )
    repair_type = forms.ModelChoiceField(queryset = BaseRepairType.objects.all(), label='ประเภทการซ่อม', required=True)
    #car = forms.ModelChoiceField(queryset = BaseCar.objects.all(), label='เครื่องจักร/ทะเบียนรถ', required=True)
    
    car = forms.ModelChoiceField(
        queryset=BaseCar.objects.all(),
        label='ทะเบียนรถ/ เครื่องจักร/ หน่วยงาน',
        widget=Select2Widget(),
        required=True,
    )
    

    expense_dept = forms.ModelChoiceField(queryset = BaseExpenseDepartment.objects.all(), label='แผนกค่าใช้จ่าย', required=True)
    urgency = forms.ModelChoiceField(queryset = BaseUrgency.objects.all(), label='ระดับความเร่งด่วน', required=True)

    expenses = forms.ModelMultipleChoiceField(
        label='ค่าใช้จ่าย',
        queryset=BaseExpenses.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'radio-inline list-unstyled'}),
        required=True
    )

    agency = forms.ModelChoiceField(queryset = BaseAgency.objects.all(), label='หน่วยงาน', required=True)

    class Meta:
        model = Requisition
        fields = ('name','chief_approve_user_name', 'branch_company', 'agency', 'expense_dept', 'rq_type', 'car', 'repair_type', 'broke_type', 'desired_date', 'urgency', 'mile', 'note', 'expenses', 'memorandum_pdf', 'ma_id', 'ma_ref_no') #สร้าง auto อ้างอิงจากฟิลด์ใน db , 'repair_type', 'car' 04-06-2024 เอาออกก่อน
        widgets = {
        'memorandum_pdf' : MyClearableFileInput,
        'branch_company': forms.HiddenInput(),
        'ma_id': forms.HiddenInput(),
        'ma_ref_no': forms.HiddenInput(),
        'desired_date': forms.DateInput(format=('%d/%m/%Y'), attrs={'class':'form-control', 'placeholder':'Select a date', 'type':'date', 'required':'True'}),
        'car': Select2Widget(attrs={'data-placeholder': 'Search by name or code'}),
        'note': forms.Textarea(attrs={'rows': 3,}),
        }
        labels = {
            'section': _('แผนก'),
            'urgency': _('ระดับความเร่งด่วน'),
            'memorandum_pdf': _('ใบบันทึกข้อความ'),
            'repair_type': _('ประเภทการซ่อม'),
            'car': _('เครื่องจักร/ทะเบียนรถ'),
            'broke_type': _('สาเหตุ'),
            'expense_dept': _('แผนกค่าใช้จ่าย'),
            'desired_date': _('วันที่ต้องการ'),
            'mile': _('*** เลขไมล์/เลขชั่วโมง'),
            'ma_ref_no': _('อ้างอิงเลขที่ใบแจ้งซ่อม'),
        }

class RequisitionItemForm(forms.ModelForm):
    class Meta:
        model = RequisitionItem
        fields = ('requisition_id', 'product_name', 'description', 'quantity','quantity_pr','quantity_take', 'machine','desired_date','unit','urgency','product') #สร้าง auto อ้างอิงจากฟิลด์ใน db
        widgets = {
        'desired_date': forms.DateInput(format=('%d/%m/%Y'), attrs={'class':'form-control', 'placeholder':'Select a date', 'type':'date'}),
        'description': forms.Textarea(attrs={'rows':4, 'cols':15}),
        'requisition_id': forms.HiddenInput(),
        }

RequisitionItemFormset = formset_factory(RequisitionItemForm)
RequisitionItemModelFormset = modelformset_factory(
    RequisitionItem,
    fields = ('product_name', 'description', 'quantity','quantity_take', 'machine','desired_date','unit','urgency'),
    extra=1,
    widgets = {
        'desired_date': forms.DateInput(format=('%d/%m/%Y'), attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date','style': 'width:55px'}),
        'description': forms.Textarea(attrs={'rows':1, 'cols':10}),
    }
)

class PurchaseRequisitionForm(forms.ModelForm):
    def __init__(self,request,*args,**kwargs):
        super (PurchaseRequisitionForm,self).__init__(*args,**kwargs)
        self.fields['organizer'] = forms.ModelChoiceField(label='ส่งให้เจ้าหน้าที่จัดซื้อ', queryset= User.objects.filter(groups__name='จัดซื้อ', userprofile__branch_company__code = request.session.get('company_code', 'ALL')))
        position = PositionBasePermission.objects.filter(base_permission__codename='CAAPR', branch_company__code = request.session.get('company_code', 'ALL')).values('position_id')
        user_profile = UserProfile.objects.filter(position__in = position, branch_company__code = request.session.get('company_code', 'ALL')).values('user__id')
        self.fields['approver_user'] = forms.ModelChoiceField(label='ผู้อนุมัติใบขอซื้อ', queryset = User.objects.filter(id__in = user_profile))
        
        self.fields['address_company'].queryset = address_company_queryset(request.session.get('company_code', 'ALL'))

    class Meta:
       model = PurchaseRequisition 
       fields = ('note', 'branch_company', 'organizer', 'approver_user', 'address_company')
       widgets = {
        'branch_company': forms.HiddenInput(),
        'note': forms.Textarea(attrs={'rows': 3,}),
       }
       labels = {
            'address_company': _('ที่อยู่ตามจดทะเบียน'),
        }
#ใบสั่งซื้อ
class PurchaseOrderForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
       super().__init__(*args, **kwargs)
       self.fields['address_company'].queryset = address_company_queryset(self.instance.branch_company)
       if self.instance.branch_company is not None:
           self.fields['approver_user'] = forms.ModelChoiceField(label='ผู้อนุมัติใบสั่งซื้อ/ใบสั่งจ้าง', queryset= po_approver_user_queryset(self.instance.branch_company, self.instance.approver_user_id), required=False)

    class Meta:
       model = PurchaseOrder
       fields = ('distributor','credit','shipping','vat_type', 'address_company', 'approver_user', 'due_receive_update', 'quotation_pdf', 'po_type',) #'po_type', 17-05-2024
       widgets = {
        'quotation_pdf' : MyClearableFileInput,
        'distributor': forms.HiddenInput(),#dataList
        'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'due_receive_update' : forms.DateInput(attrs={'class':'form-control is-invalid', 'placeholder':'Select a date', 'type':'date', 'required':''}),
        'po_type': forms.RadioSelect(attrs={'class':'list-unstyled'}),
        }
       labels = {
            'distributor': _('ผู้จำหน่าย'),
            'credit': _('เครดิต'),
            'shipping': _('ขนส่งโดย'),
            'vat_type': _('ชนิดภาษี'),
            'stockman_user': _('เจ้าหน้าที่จัดซื้อ'),
            'quotation_pdf': _('ใบเสนอราคา'),
            'address_company': _('ที่อยู่ตามจดทะเบียน'),
            'due_receive_update': _('วันที่กำหนดรับของ'),
            'po_type': _('ประเภทใบสั่งซื้อ/ใบสั่งจ้าง'),
        }

class PurchaseOrderAddressCompanyForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
       super().__init__(*args, **kwargs)
       self.fields['address_company'].queryset = address_company_queryset(self.instance.branch_company)

    class Meta:
       model = PurchaseOrder
       fields = ('address_company',)
       labels = {
            'address_company': _('ที่อยู่ตามจดทะเบียน'),
        }

class PurchaseOrderCancelForm(forms.ModelForm):
    cancel_reason = forms.CharField(max_length=100, required=True, label='เหตุผลการยกเลิกรายการ')
    class Meta:
       model = PurchaseOrder
       fields = ('cancel_reason',)

class PurchaseOrderFromComparisonPriceForm(forms.ModelForm):
    def __init__(self,request,*args,**kwargs):
        super (PurchaseOrderFromComparisonPriceForm,self).__init__(*args,**kwargs)
        self.fields['address_company'].queryset = address_company_queryset(request.session.get('company_code', 'ALL'))
        #ผู้อนุมัติของใบที่ออกจาก CP ถูกดึงมาจากใบ CP จึงต้องคงไว้ใน queryset แม้ไม่มีสิทธิ CAAPO
        cp_approver_user = self.initial.get('approver_user') or self.instance.approver_user_id
        self.fields['approver_user'] = forms.ModelChoiceField(label='ผู้อนุมัติใบสั่งซื้อ/ใบสั่งจ้าง', queryset= po_approver_user_queryset(request.session.get('company_code', 'ALL'), cp_approver_user), required=False)
        #self.fields['cp'] = forms.ModelChoiceField(label='เลขที่ใบเปรียบเทียบราคา', queryset=ComparisonPrice.objects.filter(select_bidder__isnull=False, po_ref_no = "", branch_company__code = request.session.get('company_code', 'ALL')))

    class Meta:
       model = PurchaseOrder
       fields = ('cp','shipping', 'address_company', 'approver_user', 'due_receive_update', 'po_type',) #'po_type', 17-05-2024
       widgets = {
        'cp': forms.HiddenInput(),
        'created': forms.DateInput(attrs={'class':'form-control','size': 3 , 'placeholder':'Select a date', 'type':'date'}),
        'due_receive_update' : forms.DateInput(attrs={'class':'form-control is-invalid', 'placeholder':'Select a date', 'type':'date', 'required':''}),
        'po_type': forms.RadioSelect(attrs={'class':'list-unstyled'}),
        }
       labels = {
            'shipping': _('ขนส่งโดย'),
            'address_company': _('ที่อยู่ตามจดทะเบียน'),
            'due_receive_update': _('วันที่กำหนดรับของ'),
            'po_type': _('ประเภทใบสั่งซื้อ/ใบสั่งจ้าง'),
        }


class PurchaseOrderPriceForm(forms.ModelForm):
    class Meta:
       model = PurchaseOrder
       fields = ('total_price','discount','total_after_discount','vat','amount','freight','note','delivery')
       widgets={
        'total_price': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control','value':'0.00', 'placeholder':'0.00'}),
        'discount': forms.TextInput(attrs={'size': 3 ,'class': 'form-control', 'placeholder':'0.00'}),
        'total_after_discount': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control','value':'0.00', 'placeholder':'0.00'}),
        'vat': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control','value':'0.00', 'placeholder':'0.00'}),
        'amount': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control','value':'0.00', 'placeholder':'0.00'}),
        'freight': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control', 'placeholder':'0.00'}),
        'note': forms.Textarea(attrs={'rows': 3,}),
        }
       labels = {
            'note': _('หมายเหตุ/เงื่อนไขการสั่งซื้อ/สั่งจ้าง'),
            'delivery': _('สถานที่จัดส่ง'),
        } 

class PurchaseOrderItemForm(forms.ModelForm):
    class Meta:
       model = PurchaseOrderItem
       fields = ('item','quantity','unit_price','price')

PurchaseOrderItemFormset = formset_factory(PurchaseOrderItemForm)
PurchaseOrderItemModelFormset = modelformset_factory(
    PurchaseOrderItem,
    fields=('item','quantity','unit_price','discount','price','unit','description'),
    extra=1,
    widgets={
        'item': forms.HiddenInput(attrs={'class': 'form-control item'}),#dataList
        'quantity': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control quantity'}),
        'unit_price': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control unit-price text-right'}),
        'discount': forms.TextInput(attrs={'placeholder':'0.00 ', 'class': 'form-control discount text-right'}),
        'price': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control price text-right'}),
        'description': forms.Textarea(attrs={'rows': 1}),
    }
)

# 16-01-2024 เปลี่ยน extra=1 เป็น extra=0
PurchaseOrderItemInlineFormset = inlineformset_factory(
    PurchaseOrder,
    PurchaseOrderItem,
    fields=('id','item','quantity','unit_price','discount','price','unit','description'),
    extra=0,
    widgets={
        'item': forms.HiddenInput(attrs={'class': 'form-control item'}),#dataList
        'quantity': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control quantity'}),
        'unit_price': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control unit-price text-right'}),
        'discount': forms.TextInput(attrs={'placeholder':'0.00 ', 'class': 'form-control discount text-right'}),
        'price': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control price text-right'}),
        'description': forms.Textarea(attrs={'rows': 1}),
    }
    , can_delete=True
)

class PurchaseOrderReceiptForm(forms.ModelForm):
    class Meta:
       model = PurchaseOrder
       fields = ('receipt_pdf',)
       widgets = {
        'receipt_pdf' : MyClearableFileInput,
        }
       labels = {
            'receipt_pdf': _('ใบรับสินค้า'),
        }

class RequisitionMemorandumForm(forms.ModelForm):
    class Meta:
       model = Requisition
       fields = ('memorandum_pdf',)
       widgets = {
        'memorandum_pdf' : MyClearableFileInput,
        }
       labels = {
            'memorandum_pdf': _('เอกสารแนบ'),
        }

class PurchaseRequisitionAddressCompanyForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
       super().__init__(*args, **kwargs)
       self.fields['address_company'].queryset = address_company_queryset(self.instance.branch_company)

    class Meta:
       model = PurchaseRequisition
       fields = ('address_company',)
       labels = {
            'address_company': _('ที่อยู่ตามจดทะเบียน'),
        }

class PurchaseRequisitionOrganizerForm(forms.ModelForm):
    def __init__(self,request,*args,**kwargs):
        super (PurchaseRequisitionOrganizerForm,self).__init__(*args,**kwargs)
        self.fields['organizer'] = forms.ModelChoiceField(label='ส่งให้เจ้าหน้าที่จัดซื้อ', queryset= User.objects.filter(groups__name='จัดซื้อ', userprofile__branch_company__code = request.session.get('company_code', 'ALL')))
    
    class Meta:
       model = PurchaseRequisition
       fields = ('organizer',)
       labels = {
            'organizer': _('ที่อยู่ตามจดทะเบียน'),
}

#ใบเปรียบเทียบราคา
class ComparisonPriceForm(forms.ModelForm):
    class Meta:
       model = ComparisonPrice
       fields = ('organizer','approver_status','examiner_status')
       widgets={
            'approver_status': forms.HiddenInput(),
            'examiner_status': forms.HiddenInput(),
       }  
       labels = {
            'organizer': _('ผู้จัดทำ'),
        }

class ComparisonPriceAddressCompanyForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
       super().__init__(*args, **kwargs)
       self.fields['address_company'].queryset = address_company_queryset(self.instance.branch_company)
    
    class Meta:
       model = ComparisonPrice
       fields = ('address_company',)
       labels = {
            'address_company': _('ที่อยู่ตามจดทะเบียน'),
        }

#แม่ ผู้จำหน่ายใบเปรียบเทียบราคา
class CPDForm(forms.Form):
    class Meta:
       model = ComparisonPriceDistributor
       fields = ('distributor','cp','credit')
       widgets={
            'cp': forms.HiddenInput()
        }   
       
class CPCancelForm(forms.ModelForm):
    cancel_reason = forms.CharField(max_length=100, required=True, label='เหตุผลการยกเลิกรายการ')
    class Meta:
       model = ComparisonPrice
       fields = ('cancel_reason',)

#แม่
class CPDModelForm(forms.ModelForm):
    class Meta:
        model = ComparisonPriceDistributor
        fields = ('distributor','cp','total_price','discount','total_after_discount','vat','amount','credit','vat_type', 'freight', 'quotation_pdf')
        widgets={
            'cp': forms.HiddenInput(),
            'distributor' : forms.HiddenInput(),
            'total_price': forms.NumberInput(attrs={'value':'0.00', 'placeholder':'0.00'}),
            'discount': forms.TextInput(attrs={'placeholder':'0.00'}),
            'total_after_discount': forms.NumberInput(attrs={'value':'0.00', 'placeholder':'0.00'}),
            'vat': forms.NumberInput(attrs={'value':'0.00', 'placeholder':'0.00'}),
            'amount': forms.NumberInput(attrs={'value':'0.00', 'placeholder':'0.00'}),
            'freight': forms.NumberInput(attrs={'placeholder':'0.00'}),
            'quotation_pdf': MyClearableFileInput,
        }
        labels = {
            'distributor': _('ผู้จำหน่าย'),
            'total_price': _('รวม'),
            'discount': _('หักส่วนลด'),
            'total_after_discount': _('จำนวนเงินหลังหักส่วนลด'),
            'vat': _('ภาษีมูลค่าเพิ่ม 7%'),
            'vat_type': _('ชนิดภาษี'),
            'amount': _('รวมเป็นเงินทั้งสิ้น'),
            'credit': _('เครดิต'),
            'freight': _('ค่าขนส่ง'),
            'quotation_pdf': _('ใบเสนอราคา'),
        } 

#แม่
CPDFormset = formset_factory(CPDForm)
CPDModelFormset = modelformset_factory(
    ComparisonPriceDistributor,
    fields=('distributor','cp'),
    extra=3,
    labels = {
            'distributor': _('ผู้จำหน่าย'),
    } 
)

#ลูก สินค้าใบเปรียบเทียบราคา
CPitemFormset = modelformset_factory(
    ComparisonPriceItem,
    fields=('item','quantity','unit','brand','unit_price','discount','price','description'),
    widgets={
        'item': forms.HiddenInput(),#dataList
        'quantity': forms.NumberInput(attrs={}),
        'unit_price': forms.NumberInput(attrs={}),
        'discount': forms.TextInput(attrs={'placeholder':'0.00'}),
        'price': forms.NumberInput(attrs={}),
        'description': forms.Textarea(attrs={'rows': 1}),
    },
    labels = {
        'item': _('สินค้า'),
    },
    extra=1
)

# 16-01-2024 เปลี่ยน extra=1 เป็น extra=0
CPitemInlineFormset = inlineformset_factory(
    ComparisonPriceDistributor,
    ComparisonPriceItem,
    fields=('item','quantity','unit','brand','unit_price','discount','price','description'),
    widgets={
        'item': forms.HiddenInput(),#dataList
        'quantity': forms.NumberInput(attrs={}),
        'unit_price': forms.NumberInput(attrs={}),
        'discount': forms.TextInput(attrs={'placeholder':'0.00'}),
        'price': forms.NumberInput(attrs={}),
        'description': forms.Textarea(attrs={'rows': 1}),
    },
    labels = {
        'item': _('สินค้า'),
    },
    extra=0
    , can_delete=True
)

class CPSelectBidderForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
       super().__init__(*args, **kwargs)
       self.fields['address_company'].queryset = address_company_queryset(self.instance.branch_company)

    class Meta:
       model = ComparisonPrice
       fields = ('select_bidder','base_spares_type','note', 'cm_type', 'address_company', 'examiner_user', 'approver_user', 'amount_diff')
       widgets={
            'select_bidder': forms.HiddenInput(),#dataList
            'base_spares_type': forms.RadioSelect(attrs={'class':'list-unstyled'}),
            'cm_type': forms.RadioSelect(attrs={'class':'list-unstyled'}),
            'amount_diff': forms.HiddenInput(),
            'note': forms.Textarea(attrs={'rows': 3,}),
       }
       labels = {
            'select_bidder': _('เลือกผู้จัดจำหน่าย'),
            'base_spares_type': _('ชนิดอะไหล่'),
            'cm_type': _('ประเภทใบเปรียบเทียบ'),
            'note': _('หมายเหตุ'),
            'address_company': _('ที่อยู่ตามจดทะเบียน'),
            'amount_diff': _('ราคาส่วนต่าง/ส่วนลด'),
        }

#ใบรับสินค้า
class ReceiveForm(forms.ModelForm):
    po = forms.ModelChoiceField(label='เลขที่ใบสั่งซื้อ/ใบสั่งจ้าง', queryset=PurchaseOrder.objects.filter(approver_status=2))
    class Meta:
       model = Receive
       fields = ('po','tax_invoice','receive_user')
       widgets={
            'receive_user': forms.HiddenInput(),
       }  
       labels = {
            'po': _('เลขที่ใบสั่งซื้อ/ใบสั่งจ้าง'),
            'tax_invoice': _('เลขที่ใบกำกับภาษี'),
        }

class ReceivePriceForm(forms.ModelForm):
    class Meta:
       model = Receive
       fields = ('total_price','discount','total_after_discount','vat','amount','freight')
       widgets={
        'total_price': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control', 'placeholder':'0.00'}),
        'discount': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control', 'placeholder':'0.00'}),
        'total_after_discount': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control', 'placeholder':'0.00'}),
        'vat': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control', 'placeholder':'0.00'}),
        'amount': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control', 'placeholder':'0.00'}),
        'freight': forms.NumberInput(attrs={'size': 3 ,'class': 'form-control', 'placeholder':'0.00'}),
        }

class ReceiveItemForm(forms.ModelForm):
    class Meta:
       model = ReceiveItem
       fields = ('item','quantity','unit_price','price')

ReceiveItemInlineFormset = inlineformset_factory(
    Receive,
    ReceiveItem,
    fields=('item','unit_price','price','quantity'),
    widgets={
        'item': forms.HiddenInput(),
        'unit_price': forms.NumberInput(attrs={}),
        'price': forms.NumberInput(attrs={}),
        'quantity': forms.HiddenInput(),
    },
    extra=1,
    max_num=1
)

class RateDistributorForm(forms.ModelForm):
    counsel = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows":"3"}), label='ข้อเสนอแนะ')
    class Meta:
        model = RateDistributor
        fields = ('distributor', 'price_rate','quantity_rate','service_rate','safety_rate','counsel')
        labels = {'distributor': 'ผู้จำหน่าย'}
        widgets={
                'distributor': forms.HiddenInput(),
                'price_rate': forms.HiddenInput(),
                'quantity_rate': forms.HiddenInput(),
                'service_rate': forms.HiddenInput(),
                'safety_rate': forms.HiddenInput(),
                'total_rate': forms.HiddenInput(),
            }
        

#new admin check error id 23-03-2023
def has_only_en(name):
    char_set = string.ascii_letters + string.digits + "-"
    return all((True if x in char_set else False for x in name))

class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # ช่องรหัสสินค้าพิมพ์ได้แค่ A-Z ตัวพิมพ์ใหญ่ 0-9 และขีด - (พิมพ์ตัวเล็กเปลี่ยนเป็นตัวใหญ่ให้) ฝั่ง server เช็คซ้ำใน clean()
        if 'id' in self.fields:
            self.fields['id'].widget.attrs.update({
                'pattern': r'[A-Z0-9\-]+',
                'title': 'ใช้ได้เฉพาะตัวอักษรภาษาอังกฤษตัวพิมพ์ใหญ่ A-Z ตัวเลข 0-9 และขีด -',
                'oninput': "this.value = this.value.toUpperCase().replace(/[^A-Z0-9-]/g, '')",
                'autocomplete': 'off',
            })
            self.fields['id'].help_text = 'ภาษาอังกฤษตัวพิมพ์ใหญ่ A-Z ตัวเลข 0-9 และขีด - เท่านั้น (พิมพ์ตัวเล็กระบบเปลี่ยนเป็นตัวใหญ่ให้)'

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)

        # ถ้าไม่มีสิทธิ์แก้ไขไม่ต้อง required
        if not self.has_change_permission(request, obj):
            form.base_fields['unit'].required = False
        else:
            form.base_fields['unit'].required = True

    def clean(self):
        cleaned_data = self.cleaned_data
        id = cleaned_data.get('id')
        hoen = has_only_en(id)

        unit = self.cleaned_data.get('unit')

        if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
            raise forms.ValidationError(u"รหัสสินค้าผิด ("+ str(id) +") มีตัวอักษรภาษาไทย ไม่สามารถบันทึกได้ กรุณาใส่รหัสสินค้าใหม่")
        if not id.isupper() and not id.replace('-', '').isdigit():  # Check if id contains only uppercase letters
            raise forms.ValidationError(u"รหัสสินค้าผิด ("+ str(id) +") ต้องเป็นตัวพิมพ์ใหญ่เท่านั้น ไม่สามารถบันทึกได้ กรุณาใส่รหัสสินค้าใหม่")
        if id.find('O-') != -1 : #เช็ค O- ในรหัส
            raise forms.ValidationError(u"รหัสสินค้าผิด XX-XO-001 ต้องเป็น XX-X0-001 (ขีดเอ็กซ์โอ ต้องเป็น ขีดเอ็กซ์ศูนย์) ไม่สามารถบันทึกได้ กรุณาใส่รหัสสินค้าใหม่")
        if not unit:
            raise forms.ValidationError('กรุณาเลือกหน่วยสินค้า')

        return cleaned_data
    
class BaseCarAdminForm(forms.ModelForm):
    class Meta:
        model = BaseCar
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        group = self.fields.get('machine_group')
        if group is not None:
            from stock.models import BaseCarType
            # {id ชนิดรถ: id กลุ่มเริ่มต้น} ให้ basecar_machine_group.js เติมกลุ่มเมื่อเปลี่ยนชนิดรถ
            defaults = dict(BaseCarType.objects.filter(default_machine_group__isnull=False)
                            .values_list('id', 'default_machine_group_id'))
            # ใน admin ช่อง FK ถูกห่อด้วย RelatedFieldWidgetWrapper ต้องใส่ attr ที่ widget ข้างใน
            widget = getattr(group.widget, 'widget', group.widget)
            widget.attrs['data-type-defaults'] = json.dumps({str(k): v for k, v in defaults.items()})
            group.help_text = 'เลือกชนิดรถ/เครื่องจักรแล้วจะเติมกลุ่มเริ่มต้นของชนิดนั้นให้ แก้เองได้ ถ้าเว้นว่างจะใช้กลุ่มเริ่มต้นตอนบันทึก'

    def clean(self):
        cleaned_data = self.cleaned_data
        car_type = cleaned_data.get('car_type')
        if not cleaned_data.get('machine_group') and car_type is not None and car_type.default_machine_group_id:
            cleaned_data['machine_group'] = car_type.default_machine_group
        #ลบช่องว่างหน้าและหลัง
        code = cleaned_data.get('code').strip() if cleaned_data.get('code') else ''
        name = cleaned_data.get('name').strip() if cleaned_data.get('name') else ''
        
        hoen = has_only_en(code)

        if not hoen: #เช็คตัวอักษรภาษาไทยในรหัส
            raise forms.ValidationError(u"code เครื่องจักร/ทะเบียนรถ/หน่วยงาน ผิด ("+ str(code) +") มีตัวอักษรภาษาไทย ไม่สามารถบันทึกได้ กรุณาใส่รหัสสินค้าใหม่")
        if not code.isupper():  #เช็คตัวอักษรพิมใหญ่
            raise forms.ValidationError(u"code เครื่องจักร/ทะเบียนรถ/หน่วยงาน ผิด ("+ str(code) +") ต้องเป็นตัวพิมพ์ใหญ่เท่านั้น ไม่สามารถบันทึกได้ กรุณาใส่รหัสสินค้าใหม่")
        
        cleaned_data['code'] = code
        cleaned_data['name'] = name
        return cleaned_data

#####################################################
#################### ใบแจ้งซ่อม #######################
#####################################################
LC_CHOICES =( 
    ("ซ่อมเอง", "ซ่อมเอง"), 
    ("ส่งซ่อมนอก", "ส่งซ่อมนอก"),
) 

BOOL_CHOICES = ((True, 'Yes'), (False, 'No'))

class MaintenanceForm(forms.ModelForm):
    repair_name = forms.ModelChoiceField(
        queryset = User.objects.order_by('first_name', 'last_name'),
        label='ช่างช่อม',
        required=False
    )
    chief_name = forms.ModelChoiceField(
        queryset = User.objects.filter(groups__name='หัวหน้างาน').order_by('first_name', 'last_name'),
        label='หัวช่างซ่อมบำรุง',
        required=True
    )
    contact_name = forms.ModelChoiceField(
        queryset = User.objects.order_by('first_name', 'last_name'),
        label='ผู้ติดต่อ',
        required=False
    )
    sender_name = forms.ModelChoiceField(
        queryset = User.objects.order_by('first_name', 'last_name'),
        label='ผู้จัดส่งงาน',
        required=False
    )
    location = forms.ChoiceField(choices = LC_CHOICES, label='สถานที่ซ่อม')
    is_complete = forms.TypedChoiceField(
                   coerce=lambda x: x == 'True',
                   choices=((True, 'ปิดสรุปได้ กลับมาใช้งานได้ปกติ ในระยะเวลา 7 วัน'),), #choices=((True, 'ปิดสรุปได้ กลับมาใช้งานได้ปกติ'), (False, 'ปิดสรุปไม่ได้ เหตุผล')),
                   widget=forms.RadioSelect
                )

    class Meta:
       model = Maintenance
       fields = ('location', 'repair_type', 'repair_name', 'chief_name', 'chief_update', 'detail', 'repair_note', 'work_hour', 'force_day', 'force_hour', 'start_rp', 'end_rp', 'sum_up', 'ma_type', 'is_complete', 'fail_reason', 'distributor', 'amount','contact_name', 'sender_name', 'ma_pdf')
       widgets = {
         'distributor': forms.HiddenInput(),#dataList
         'detail': forms.Textarea(attrs={'rows': 3}),
         'repair_note': forms.Textarea(attrs={'rows': 3}),
         'sum_up': forms.Textarea(attrs={'rows': 5}),
         'chief_update': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
         'start_rp': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
         'end_rp': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
         'ma_type': forms.RadioSelect(attrs={'class': 'radio-inline list-unstyled'}),
         'fail_reason': forms.Textarea(attrs={'rows': 4, 'style': 'height: 100px;'}),
         'ma_pdf': MyClearableFileInput,
        }
       labels = {
            'location': _('สถานที่ซ่อม'),
            'distributor': _('ชื่อร้าน ส่งซ่อมนอก/ Sub-Contract'),
            'amount': _('ราคา'),
            'chief_update': _('วันที่ / เวลา'),
            'repair_type': _('ประเภทการซ่อม'),
            'ma_type':  _('ประเภทใบแจ้งซ่อม'),
        }

class MaintenanceAddressCompanyForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
       super().__init__(*args, **kwargs)
       self.fields['address_company'].queryset = address_company_queryset(self.instance.branch_company)

    class Meta:
       model = Maintenance
       fields = ('address_company',)
       labels = {
            'address_company': _('ที่อยู่ตามจดทะเบียน'),
        }

class CarLogbookForm(forms.ModelForm):
    def __init__(self,*args,**kwargs):
        super (CarLogbookForm,self).__init__(*args,**kwargs)
        self.fields['car'].label_from_instance = lambda obj: f"{obj.code} : {obj.name}"  #มี car1 และ car2

    name = forms.ModelChoiceField(
        queryset = User.objects.order_by('first_name', 'last_name'),
        label='ชื่อ',
        required=True
    )    

    car = forms.ModelChoiceField(
        queryset=BaseCar.objects.all(),
        label='ทะเบียนรถ/ เครื่องจักร/ หน่วยงาน',
        widget=Select2Widget(),
        required=True,
        to_field_name='id'
    )

    job1 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.all(), label='รายละเอียดงานที่ 1', required=True)
    job2 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.all(), label='รายละเอียดงานที่ 2', required=False)
    job3 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.all(), label='รายละเอียดงานที่ 3', required=False)
    job4 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.all(), label='รายละเอียดงานที่ 4', required=False)

    class Meta:
        model = CarLogbook
        fields = ('created', 'name', 'branch_company', 'car', 'image_mile', 'mile_start', 'mile_end'
                    , 'job1_id', 'job1', 'start_job1', 'end_job1', 'exd_job1'
                    , 'job2_id', 'job2', 'start_job2', 'end_job2', 'exd_job2'
                    , 'job3_id', 'job3', 'start_job3', 'end_job3', 'exd_job3'
                    , 'job4_id', 'job4', 'start_job4', 'end_job4', 'exd_job4'
                    , 'note', 'oil', 'gas', 'engine', 'hydraulic', 'grease', 'coolant', 'DW_water') #สร้าง auto อ้างอิงจากฟิลด์ใน db , 'repair_type', 'car' 04-06-2024 เอาออกก่อน
        widgets = {
            #input type=date ต้องได้ค่าแบบ YYYY-MM-DD เสมอ (หน้าแก้ไขแสดงวันที่เดิมให้แก้ได้)
            'created' : forms.DateInput(format='%Y-%m-%d', attrs={'class':'form-control is-invalid', 'placeholder':'Select a date', 'type':'date', 'required':''}),
            'image_mile': forms.ClearableFileInput(
                attrs={
                    'accept': 'image/*',   # only images
                    'capture': 'environment'  # open camera by default (on mobile)
                }
            ),
            'job1_id' : forms.HiddenInput(),
            'job2_id' : forms.HiddenInput(),
            'job3_id' : forms.HiddenInput(),
            'job4_id' : forms.HiddenInput(),
            'branch_company' : forms.HiddenInput(),
            'start_job1': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time','required': 'true'}),
            'end_job1': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time','required': 'true'}),

            'start_job2': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time',}),
            'end_job2': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time',}),

            'start_job3': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time',}),
            'end_job3': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time',}),

            'start_job4': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time',}),
            'end_job4': forms.TimeInput(format='%H:%M', attrs={'class':'form-control', 'type': 'time',}),
            'name': Select2Widget(attrs={
                'class': 'form-control django-select2',  # Bootstrap + select2 class
                'style': 'width: 100%;',  # ensures width fills container
            }),
            'car': Select2Widget(attrs={'data-placeholder': 'Search by name or code'}),
            'note': forms.Textarea(attrs={'rows': 3,}),
        }
        labels = {
            'name': _('ชื่อ'),
            'car': _('เครื่องจักร/ทะเบียนรถ'),
        }

class RoiCarLogbookForm(forms.ModelForm):
    def __init__(self,*args,**kwargs):
        super (RoiCarLogbookForm,self).__init__(*args,**kwargs)
        self.fields['car'].label_from_instance = lambda obj: f"{obj.code} : {obj.name}"  #มี car1 และ car2

    name = forms.ModelChoiceField(
        queryset = User.objects.order_by('first_name', 'last_name'),
        label='ชื่อ',
        required=True
    )    

    car = forms.ModelChoiceField(
        queryset=BaseCar.objects.all(),
        label='ทะเบียนรถ/ เครื่องจักร/ หน่วยงาน',
        widget=Select2Widget(),
        required=True,
        to_field_name='id'
    )

    orig1 = forms.ModelChoiceField(queryset = BaseOrigSta.objects.all(), label='ต้นทางที่ 1', required=True)
    orig2 = forms.ModelChoiceField(queryset = BaseOrigSta.objects.all(), label='ต้นทางที่ 2', required=False)
    orig3 = forms.ModelChoiceField(queryset = BaseOrigSta.objects.all(), label='ต้นทางที่ 3', required=False)
    orig4 = forms.ModelChoiceField(queryset = BaseOrigSta.objects.all(), label='ต้นทางที่ 4', required=False)
    orig5 = forms.ModelChoiceField(queryset = BaseOrigSta.objects.all(), label='ต้นทางที่ 5', required=False)
    orig6 = forms.ModelChoiceField(queryset = BaseOrigSta.objects.all(), label='ต้นทางที่ 6', required=False)

    job1 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.filter(car_dep = 4), label='สถานที่จัดส่งที่ 1', required=True)
    job2 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.filter(car_dep = 4), label='สถานที่จัดส่งที่ 2', required=False)
    job3 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.filter(car_dep = 4), label='สถานที่จัดส่งที่ 3', required=False)
    job4 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.filter(car_dep = 4), label='สถานที่จัดส่งที่ 4', required=False)
    job5 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.filter(car_dep = 4), label='สถานที่จัดส่งที่ 5', required=False)
    job6 = forms.ModelChoiceField(queryset = BaseJobCarDep.objects.filter(car_dep = 4), label='สถานที่จัดส่งที่ 6', required=False)

    class Meta:
        model = CarLogbook
        fields = ('created', 'name', 'branch_company', 'car', 'image_mile', 'mile_start', 'mile_end'
                  ,'orig1', 'mile_start_job1', 'mile_end_job1', 'job1_id', 'job1'
                  ,'orig2', 'mile_start_job2', 'mile_end_job2', 'job2_id', 'job2'
                  ,'orig3', 'mile_start_job3', 'mile_end_job3', 'job3_id', 'job3'
                  ,'orig4', 'mile_start_job4', 'mile_end_job4', 'job4_id', 'job4'
                  ,'orig5', 'mile_start_job5', 'mile_end_job5', 'job5_id', 'job5'
                  ,'orig6', 'mile_start_job6', 'mile_end_job6', 'job6_id', 'job6'
                  , 'note', 'oil', 'gas', 'engine', 'hydraulic', 'grease', 'coolant', 'DW_water') #สร้าง auto อ้างอิงจากฟิลด์ใน db , 'repair_type', 'car' 04-06-2024 เอาออกก่อน
        widgets = {
            #input type=date ต้องได้ค่าแบบ YYYY-MM-DD เสมอ (หน้าแก้ไขแสดงวันที่เดิมให้แก้ได้)
            'created' : forms.DateInput(format='%Y-%m-%d', attrs={'class':'form-control is-invalid', 'placeholder':'Select a date', 'type':'date', 'required':''}),
            'image_mile': forms.ClearableFileInput(
                attrs={
                    'accept': 'image/*',   # only images
                    'capture': 'environment'  # open camera by default (on mobile)
                }
            ),
            'branch_company' : forms.HiddenInput(),
            'job1_id' : forms.HiddenInput(),
            'job2_id' : forms.HiddenInput(),
            'job3_id' : forms.HiddenInput(),
            'job4_id' : forms.HiddenInput(),
            'job5_id' : forms.HiddenInput(),
            'job6_id' : forms.HiddenInput(),
            'name': Select2Widget(attrs={
                'class': 'form-control django-select2',  # Bootstrap + select2 class
                'style': 'width: 100%;',  # ensures width fills container
            }),
            'car': Select2Widget(attrs={'data-placeholder': 'Search by name or code'}),
            'note': forms.Textarea(attrs={'rows': 3,}),
        }
        labels = {
            'name': _('ชื่อ'),
            'car': _('เครื่องจักร/ทะเบียนรถ'),
        }


CAR_STATE_CHOICES = (
    ('', '----------'),
    ('สามารถทำการเคลื่อนย้ายได้', 'สามารถทำการเคลื่อนย้ายได้'),
    ('ไม่สามารถทำการเคลื่อนย้ายได้', 'ไม่สามารถทำการเคลื่อนย้ายได้'),
)

# create form Maintenance
class CrMaintenanceForm(forms.ModelForm):
    def __init__(self,request,*args,**kwargs):
        super (CrMaintenanceForm,self).__init__(*args,**kwargs)
        self.fields['car'].label_from_instance = lambda obj: f"{obj.code} : {obj.name}"  #มี car1 และ car2

    name = forms.ModelChoiceField(
        queryset = User.objects.all(),
        label='ชื่อ',
        required=True
    )    

    car = forms.ModelChoiceField(
        queryset=BaseCar.objects.all(),
        label='ทะเบียนรถ/ เครื่องจักร/ หน่วยงาน',
        widget=Select2Widget(),
        required=True,
        to_field_name='id'
    )

    car_state = forms.ChoiceField(choices = CAR_STATE_CHOICES, label='สภาพรถ/เครื่องจักร')

    class Meta:
        model = Maintenance
        fields = ('name', 'branch_company', 'car', 'mile', 'broke_reason', 'car_state'
                  , 'image1', 'image2', 'image3', 'image4', 'approve_status')
        widgets = {
            'image1': forms.ClearableFileInput(
                attrs={
                    'accept': 'image/*',   # only images
                    'capture': 'environment'  # open camera by default (on mobile)
                }
            ),
            'image2': forms.ClearableFileInput(
                attrs={
                    'accept': 'image/*',   # only images
                    'capture': 'environment'  # open camera by default (on mobile)
                }
            ),
            'image3': forms.ClearableFileInput(
                attrs={
                    'accept': 'image/*',   # only images
                    'capture': 'environment'  # open camera by default (on mobile)
                }
            ),
            'image4': forms.ClearableFileInput(
                attrs={
                    'accept': 'image/*',   # only images
                    'capture': 'environment'  # open camera by default (on mobile)
                }
            ),            
            'branch_company' : forms.HiddenInput(),
            'approve_status' : forms.HiddenInput(),
            'name': Select2Widget(attrs={
                'class': 'form-control django-select2',  # Bootstrap + select2 class
                'style': 'width: 100%;',  # ensures width fills container
            }),
            'car': Select2Widget(attrs={'data-placeholder': 'Search by name or code'}),
            'note': forms.Textarea(attrs={'rows': 3,}),
        }
        labels = {
            'name': _('ชื่อ'),
        }

class PositionBasePermissionAdminForm(forms.ModelForm):
    """ฟอร์มสำหรับ Django Admin ของ PositionBasePermission

    - เลือกผู้ใช้ (User) แล้วระบบจะดึงตำแหน่งงานจาก UserProfile.position ให้โดยอัตโนมัติ
    - การตรวจสอบฝั่งเซิร์ฟเป็นตัวตัดสิน ไม่เชื่อ JavaScript อย่างเดียว
    """

    user = forms.ModelChoiceField(
        queryset=User.objects.select_related("userprofile", "userprofile__position")
        .order_by("first_name", "last_name", "username"),
        widget=Select2Widget(attrs={
            "data-placeholder": "ค้นหาผู้ใช้ (ชื่อ / นามสกุล / username)",
            "style": "width: 100%;",
        }),
        label="ผู้ใช้",
        required=True,
    )

    class Meta:
        model = PositionBasePermission
        fields = ("user", "position", "base_permission", "branch_company")

    @staticmethod
    def _user_label(obj):
        full_name = ("%s %s" % (obj.first_name, obj.last_name)).strip()
        return "%s (%s)" % (full_name, obj.username) if full_name else obj.username

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["user"].label_from_instance = self._user_label
        if "position" in self.fields:
            # ตำแหน่งงานถูกกำหนดโดยอัตโนมัติจากผู้ใช้ที่เลือก
            self.fields["position"].required = False
            self.fields["position"].help_text = (
                "ระบบจะกำหนดให้อัตโนมัติจากตำแหน่งงานของผู้ใช้ที่เลือก"
            )

    def clean(self):
        cleaned_data = super().clean()
        user = cleaned_data.get("user")
        if not user:
            return cleaned_data

        profile = (
            UserProfile.objects.filter(user=user)
            .select_related("position")
            .first()
        )
        if profile is None:
            self.add_error(
                "user",
                "ผู้ใช้นี้ยังไม่มีข้อมูลผู้ใช้และตำแหน่งงาน (UserProfile)",
            )
        elif profile.position is None:
            self.add_error(
                "user",
                "ผู้ใช้นี้ยังไม่ได้กำหนดตำแหน่งงานใน UserProfile",
            )
        else:
            # ฝั่งเซร์ฟเป็นผู้ตัดสิน: บังคับใช้ตำแหน่งจากโปรไฟล์ของผู้ใช้เสมอ
            cleaned_data["position"] = profile.position
        return cleaned_data


class DistributorRuleForm(forms.Form):
    """ฟอร์มเพิ่ม/แก้หลักเกณฑ์ FM-PU-005 แบบถามทีละเรื่อง

    ผู้ใช้ไม่เห็น "กลุ่มเกณฑ์บังคับ" ตอบแค่ว่าข้อนี้ต้องผ่านไหม / ใช้ข้อไหนแทนได้
    แล้ว save() จัดกลุ่มใน DistributorRuleGroup ให้เอง (ข้อย่อยซ้อนได้ชั้นเดียว)
    """
    KIND_MAIN = 'main'
    KIND_CHILD = 'child'
    REQ_NO = 'no'
    REQ_YES = 'yes'
    REQ_OR = 'or'

    kind = forms.ChoiceField(choices=[(KIND_MAIN, 'ข้อหลัก'), (KIND_CHILD, 'ข้อย่อยของข้ออื่น')], widget=forms.RadioSelect)
    parent = forms.ModelChoiceField(queryset=DistributorRule.objects.none(), required=False, empty_label=None)
    code = forms.CharField(max_length=20)
    name = forms.CharField(max_length=255)
    description = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 2}))
    requirement = forms.ChoiceField(
        choices=[(REQ_NO, 'ไม่บังคับ'), (REQ_YES, 'บังคับ ต้องผ่านข้อนี้'), (REQ_OR, 'บังคับ แต่ใช้ข้ออื่นแทนได้')],
        widget=forms.RadioSelect, required=False,
    )
    alternatives = forms.ModelMultipleChoiceField(
        queryset=DistributorRule.objects.none(), required=False, widget=forms.CheckboxSelectMultiple,
    )
    children_mode = forms.ChoiceField(choices=DistributorRule.CHILDREN_MODE_CHOICES, widget=forms.RadioSelect, required=False)

    def __init__(self, *args, instance=None, **kwargs):
        self.instance = instance or DistributorRule()
        self.has_children = bool(self.instance.pk) and self.instance.children.exists()
        initial = kwargs.setdefault('initial', {})
        if self.instance.pk:
            group = self.instance.mandatory_group
            others = list(group.rules.exclude(pk=self.instance.pk)) if group else []
            initial.update({
                'kind': self.KIND_CHILD if self.instance.parent_id else self.KIND_MAIN,
                'parent': self.instance.parent_id,
                'code': self.instance.code,
                'name': self.instance.name,
                'description': self.instance.description,
                'requirement': self.REQ_OR if others else (self.REQ_YES if group else self.REQ_NO),
                'alternatives': [r.pk for r in others],
                'children_mode': self.instance.children_mode,
            })
        else:
            initial.setdefault('kind', self.KIND_CHILD if self.instance.parent_id else self.KIND_MAIN)
            initial.setdefault('parent', self.instance.parent_id)
            initial.setdefault('requirement', self.REQ_NO)
            initial.setdefault('code', self.suggest_code(self.instance.parent))
        super().__init__(*args, **kwargs)

        top_level = DistributorRule.objects.filter(parent__isnull=True)
        if self.instance.pk:
            top_level = top_level.exclude(pk=self.instance.pk)
        self.fields['parent'].queryset = top_level
        self.fields['alternatives'].queryset = top_level
        self.fields['parent'].label_from_instance = str
        self.fields['alternatives'].label_from_instance = lambda r: f"ข้อ {r.code}"

    @staticmethod
    def suggest_code(parent=None):
        """ข้อหลัก: เลขจำนวนเต็มถัดไป / ข้อย่อย: <ข้อหลัก>.<ลำดับถัดไป>"""
        if parent is not None:
            return f"{parent.code}.{parent.children.count() + 1}"
        numbers = [int(c) for c in DistributorRule.objects.filter(parent__isnull=True).values_list('code', flat=True) if c.isdigit()]
        return str(max(numbers, default=0) + 1)

    def parent_options(self):
        """ข้อหลักที่เลือกได้ + เลขข้อย่อยถัดไปของแต่ละข้อ (ให้ JS เติมช่องเลขข้อ)"""
        return [(r, self.suggest_code(r)) for r in self.fields['parent'].queryset]

    def clean(self):
        data = super().clean()
        kind = data.get('kind')
        if kind == self.KIND_CHILD:
            if self.has_children:
                self.add_error('kind', 'ข้อนี้มีข้อย่อยอยู่แล้ว เปลี่ยนเป็นข้อย่อยไม่ได้')
            if not data.get('parent'):
                self.add_error('parent', 'เลือกข้อหลักที่ข้อนี้อยู่ใต้')
        elif kind == self.KIND_MAIN:
            if not data.get('requirement'):
                self.add_error('requirement', 'เลือกว่าต้องผ่านข้อนี้ไหม')
            elif data['requirement'] == self.REQ_OR and not data.get('alternatives'):
                self.add_error('alternatives', 'เลือกข้อที่ใช้แทนได้อย่างน้อย 1 ข้อ')

        code = data.get('code', '').strip()
        duplicate = DistributorRule.objects.filter(code=code, is_active=True).exclude(pk=self.instance.pk).first()
        if code and duplicate:
            self.add_error('code', f'เลขข้อ {code} ซ้ำกับ "{duplicate.name}"')
        data['code'] = code
        return data

    def save(self):
        from django.db import transaction
        from django.db.models import Max

        data = self.cleaned_data
        rule = self.instance
        is_child = data['kind'] == self.KIND_CHILD
        new_parent = data['parent'] if is_child else None

        with transaction.atomic():
            if rule.pk is None or rule.parent_id != (new_parent.pk if new_parent else None):
                # ข้อใหม่ / ย้ายไปอยู่ใต้ข้ออื่น -> ต่อท้ายพี่น้องชุดใหม่
                siblings = DistributorRule.objects.filter(parent=new_parent).exclude(pk=rule.pk)
                rule.order = (siblings.aggregate(m=Max('order'))['m'] or 0) + 10
            rule.parent = new_parent
            rule.code = data['code']
            rule.name = data['name']
            rule.description = data['description'] or None
            if self.has_children and data.get('children_mode'):
                rule.children_mode = data['children_mode']

            old_group = rule.mandatory_group
            if is_child or data['requirement'] == self.REQ_NO:
                rule.mandatory_group = None
                rule.save()
            elif data['requirement'] == self.REQ_YES:
                if old_group is None or old_group.rules.exclude(pk=rule.pk).exists():
                    rule.mandatory_group = DistributorRuleGroup.objects.create(name='')
                rule.save()
            else:
                self._save_or_group(rule, list(data['alternatives']))
            sync_rule_groups()
        return rule

    @staticmethod
    def _save_or_group(rule, alternatives):
        """ข้อนี้ + ข้อที่ใช้แทนได้ อยู่กลุ่มเดียวกัน

        - ข้อที่เลือกมีคู่ของมันอยู่แล้ว (เช่น เลือกข้อ 8 ที่อยู่กับข้อ 9) -> รวมทั้งกลุ่มเข้ามา
        - ข้อที่เคยอยู่กลุ่มเดียวกับข้อนี้ แต่ถูกเอาติ๊กออก -> ยังบังคับอยู่ แต่แยกไปกลุ่มของตัวเอง
        """
        old_group = rule.mandatory_group
        group = old_group or next((r.mandatory_group for r in alternatives if r.mandatory_group), None)
        if group is None:
            group = DistributorRuleGroup.objects.create(name='')
        if old_group is not None:
            chosen = [r.pk for r in alternatives] + [rule.pk]
            for leftover in old_group.rules.exclude(pk__in=chosen):
                leftover.mandatory_group = DistributorRuleGroup.objects.create(name='')
                leftover.save(update_fields=['mandatory_group'])
        for alt in alternatives:
            if alt.mandatory_group_id and alt.mandatory_group_id != group.pk:
                alt.mandatory_group.rules.update(mandatory_group=group)
        for member in [rule] + alternatives:
            member.mandatory_group = group
            member.save()


def sync_rule_groups():
    """ลบกลุ่มที่ไม่มีข้อแล้ว และตั้งชื่อ / ลำดับกลุ่มใหม่จากข้อในกลุ่ม (เช่น "ข้อ 8 หรือ ข้อ 9")"""
    # ข้อย่อยไม่อยู่ในกลุ่มบังคับ ผลนับรวมไปที่ข้อหลักแทน (แก้ข้อมูลเก่าที่ตั้งไว้ผ่าน admin)
    DistributorRule.objects.filter(parent__isnull=False, mandatory_group__isnull=False).update(mandatory_group=None)
    for group in DistributorRuleGroup.objects.prefetch_related('rules'):
        rules = sorted(group.rules.all(), key=lambda r: (r.order, r.pk))
        if not rules:
            group.delete()
            continue
        name = f"ข้อ {rules[0].code} {rules[0].name}" if len(rules) == 1 else " หรือ ".join(f"ข้อ {r.code}" for r in rules)
        name, order = name[:255], rules[0].order
        if (group.name, group.order) != (name, order):
            group.name, group.order = name, order
            group.save(update_fields=['name', 'order'])
