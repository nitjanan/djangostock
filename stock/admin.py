import datetime
import logging
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urlencode

from django import forms
from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.db.models import fields
from django.forms import CheckboxSelectMultiple, MultipleChoiceField, widgets
from django.db import models
from django.forms.fields import ImageField
from import_export.admin import ImportExportModelAdmin
from import_export import fields, resources
from import_export.widgets import ForeignKeyWidget
from stock.models import BaseCredit, BaseDelivery, BaseDepartment, BaseIsoCode, BasePermission, BaseSparesType, BaseUnit, BaseVatType, Category, ComparisonPrice, ComparisonPriceDistributor, ComparisonPriceItem, Position, PositionBasePermission, Product, CartItem, Cart, Order, OrderItem, PurchaseOrder, PurchaseRequisition, Requisition, RequisitionItem, BaseApproveStatus, BaseUrgency, UserProfile, Distributor, DistributorCandidate, DistributorRuleGroup, DistributorRule, DistributorForm, BaseVisible, BaseVendorOrigin, ReceiveItem, BaseDistributorType, BaseDistributorGenre, BaseAffiliatedCompany, BasePrefix, PurchaseOrderItem, BaseCMType, BaseBranchCompany, BranchCompanyBaseAdress, BaseAddress, BaseIsoCode, Document, BaseGrade, BasePOType, BaseRepairType, BaseCar, BaseBrokeType, BaseRequisitionType, BaseExpenseDepartment, BaseExpenses, BaseAgency, Invoice, InvoiceItem, RateDistributor, BaseMAType, CarLogbook, Maintenance, BaseCarDepartment, UserCarDepartment, BaseJobCarDep, ApproveCarDepartment, PmRoundItem, BaseOrigSta, BaseCarType, PushSubscription, BaseMachineGroup, BaseCarRemarkMap
from .resources import ReceiveItemResource, DistributorResource, UserProfileResource
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html, format_html_join
from related_admin import RelatedFieldAdmin
from related_admin import getter_for_related_field
from stock.forms import ProductAdminForm, BaseCarAdminForm, PositionBasePermissionAdminForm

logger = logging.getLogger(__name__)

# Register your models here.
class CategoryAdmin(ImportExportModelAdmin):
    search_fields = ['slug', 'name']
    list_display = ('id', 'name', 'slug') #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 15 #แสดงผล 10 รายการต่อ 1 หน้า

class ProductResource(resources.ModelResource):
    unit = fields.Field(
        column_name='unit',
        attribute='unit',
        widget=ForeignKeyWidget(BaseUnit, 'name'))

    affiliated = fields.Field(
        column_name='affiliated',
        attribute='affiliated',
        widget=ForeignKeyWidget(BaseAffiliatedCompany, 'name'))
    
    category = fields.Field(
        column_name='category',
        attribute='category',
        widget=ForeignKeyWidget(Category, 'slug'))

    class Meta:
        model = Product
        fields = ('id', 'name', 'unit', 'slug', 'category', 'affiliated')
        export_order = ('id', 'name', 'unit', 'slug', 'category', 'affiliated')

class ProductAdmin(ImportExportModelAdmin):
    autocomplete_fields = ['unit','category']

    resource_class = ProductResource
    list_display = ('id', 'name', 'unit', 'slug', 'affiliated', 'qr_code') #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['id', 'name']
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    #new admin check error id 23-03-2023
    fields = ('id', 'name', 'unit', 'description', 'slug', 'category', 'affiliated')
    form = ProductAdminForm
    

class OrderAdmin(admin.ModelAdmin):
    list_display = ['id','name','email', 'total','token','created','update'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order','product', 'quantity','price','created','update'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BaseApproveStatusAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BaseExpensesAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BaseIsoCodeAdmin(ImportExportModelAdmin):
    list_display = ['id','r_code','pr_code','cm_code','po_code'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BaseUrgencyAdmin(ImportExportModelAdmin):
    list_display = ['id','name','description'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class PositionAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['name']
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class PositionBasePermissionAdmin(ImportExportModelAdmin):
    form = PositionBasePermissionAdminForm
    formfield_overrides = {
        models.ManyToManyField: {'widget': CheckboxSelectMultiple},
    }
    list_select_related = ('user', 'position')
    list_display = ['id', 'user_full_name', 'position', 'get_base_permission', 'get_branch_company']
    search_fields = ['id', 'user__first_name', 'user__last_name', 'user__username', 'position__name', 'branch_company__name']
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

    class Media:
        js = ('stock/js/position_base_permission_admin.js',)
        css = {'all': ('stock/css/position_base_permission_admin.css',)}

    def get_urls(self):
        custom_urls = [
            path(
                'user-position/',
                self.admin_site.admin_view(self.user_position_view),
                name='stock_positionbasepermission_user_position',
            ),
        ]
        return custom_urls + super().get_urls()

    def user_position_view(self, request):
        """คืนค่าตำแหน่งงานของผู้ใช้ที่เลือก (อ่านจาก UserProfile.position ในฐานข้อมูล)"""
        user_id = request.GET.get('user_id')
        if not user_id:
            return JsonResponse({'ok': False, 'error': 'missing_user_id'}, status=400)
        try:
            user = User.objects.get(pk=user_id)
        except (User.DoesNotExist, ValueError, TypeError):
            return JsonResponse({'ok': False, 'error': 'invalid_user',
                                 'message': 'ไม่พบผู้ใช้ที่เลือก'}, status=404)

        profile = UserProfile.objects.filter(user=user).select_related('position').first()
        if profile is None:
            return JsonResponse({'ok': False, 'error': 'no_profile',
                                 'message': 'ผู้ใช้นี้ยังไม่มีข้อมูลผู้ใช้และตำแหน่งงาน (UserProfile)'})
        if profile.position is None:
            return JsonResponse({'ok': False, 'error': 'no_position',
                                 'message': 'ผู้ใช้นี้ยังไม่ได้กำหนดตำแหน่งงานใน UserProfile'})
        return JsonResponse({'ok': True,
                             'position_id': profile.position.pk,
                             'position_name': str(profile.position)})

    def user_full_name(self, obj):
        if not obj.user:
            return '-'
        full_name = obj.user.get_full_name()
        return '%s (%s)' % (full_name, obj.user.username) if full_name else obj.user.username
    user_full_name.short_description = 'ผู้ใช้'
    user_full_name.admin_order_field = 'user__first_name'

    def get_base_permission(self, obj):
        items = obj.base_permission.all()
        if not items:
            return '-'
        return format_html(
            '<ul style="margin:0;padding-left:1.2em;">{}</ul>',
            format_html_join('', '<li>{}</li>', ((str(e),) for e in items)),
        )
    get_base_permission.short_description = 'สิทธิการทำงาน'

    def get_branch_company(self, obj):
        return ", ".join([str(e) for e in obj.branch_company.all()])
    get_branch_company.short_description = 'สิทธิการอนุมัติตามบริษัท'

class BaseDistributorGenreAdmin(ImportExportModelAdmin):
    search_fields = ['name']
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class BaseDistributorTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class BaseAffiliatedCompanyAdmin(ImportExportModelAdmin):
    list_display = ['id','name','name_th', 'logo_preview'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    readonly_fields = ('logo_preview',)

    def logo_preview(self, obj):
        return obj.logo_preview

    logo_preview.short_description = 'โลโก้บริษัท preview'
    logo_preview.allow_tags = True

class BaseBranchCompanyAdmin(ImportExportModelAdmin):
    list_display = ['id','code','affiliated', 'name', 'invoice_code' , 'oi_invoice_code', 'soc_code', 'oi_soc_code'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BasePrefixAdmin(ImportExportModelAdmin):
    search_fields = ['name']
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class BaseAddressAdmin(ImportExportModelAdmin):
    list_display = ['id','name_th', 'address'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BranchCompanyBaseAdressAdmin(ImportExportModelAdmin):
    list_display = ['id','branch_company', 'address'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class VatTypeWidget(ForeignKeyWidget):
    """ForeignKeyWidget ปกติมอง 0 เป็นค่าว่าง (if val:) แต่ BaseVatType id 0 = 'ไม่มี vat'
    และคอลัมน์ vat_type_id ใน DB เป็น NOT NULL จึงต้องรับ 0 และใช้ 0 เมื่อช่องว่าง"""
    def clean(self, value, row=None, *args, **kwargs):
        if value is None or str(value).strip() == '':
            value = 0
        return self.get_queryset(value, row, *args, **kwargs).get(**{self.field: int(float(value))})


class DistributorResource(resources.ModelResource):

    vat_type = fields.Field(
        column_name='vat_type',
        attribute='vat_type',
        widget=VatTypeWidget(BaseVatType, 'id'))

    prefix = fields.Field(
        column_name='prefix',
        attribute='prefix',
        widget=ForeignKeyWidget(BasePrefix, 'name'))

    type = fields.Field(
        column_name='type',
        attribute='type',
        widget=ForeignKeyWidget(BaseDistributorType, 'name'))

    genre = fields.Field(
        column_name='genre',
        attribute='genre',
        widget=ForeignKeyWidget(BaseDistributorGenre, 'name'))

    credit = fields.Field(
        column_name='credit',
        attribute='credit',
        widget=ForeignKeyWidget(BaseCredit, 'name'))

    affiliated = fields.Field(
        column_name='affiliated',
        attribute='affiliated',
        widget=ForeignKeyWidget(BaseAffiliatedCompany, 'name'))

    class Meta:
        model = Distributor
        fields = ('created', 'id', 'prefix', 'name', 'type', 'genre', 'credit', 'vat_type', 'discount', 'credit_limit', 'account_number', 'address', 'tel', 'payment', 'contact', 'affiliated', 'tex', 'fax')
        export_order = ('created', 'id', 'prefix', 'name', 'type', 'genre', 'credit', 'vat_type', 'discount', 'credit_limit', 'account_number', 'address', 'tel', 'payment', 'contact', 'affiliated', 'tex', 'fax')

class DistributorAdmin(ImportExportModelAdmin):
    autocomplete_fields = ['prefix','genre']

    resource_class = DistributorResource
    list_display = ('id', 'prefix', 'name', 'type', 'genre', 'credit', 'vat_type', 'discount', 'credit_limit', 'account_number', 'address', 'tel', 'payment', 'contact', 'affiliated', 'tex', 'fax', 'other_contact')
    search_fields = ('id', 'name','affiliated__name')

class DistributorFormInline(admin.TabularInline):
    model = DistributorForm
    extra = 0

class DistributorCandidateAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'place_source', 'place_id', 'distributor', 'requested_by', 'submitted_at', 'approved_by', 'approved_at')
    list_filter = ('status', 'place_source')
    search_fields = ('name', 'place_id', 'distributor__id')
    raw_id_fields = ('distributor',)
    inlines = [DistributorFormInline]

class BaseVendorOriginAdminForm(forms.ModelForm):
    # วางพิกัดที่ก๊อปจาก Google Maps ได้ในช่องเดียว เช่น "8.935915423841209, 98.96090612019505"
    coordinates = forms.CharField(
        label="พิกัด (Latitude, Longitude)",
        help_text="ก๊อปจาก Google Maps: คลิกขวาที่จุด แล้วกดที่ตัวเลขพิกัด เช่น 8.935915, 98.960906",
    )

    class Meta:
        model = BaseVendorOrigin
        fields = ('name', 'address', 'map_url', 'coordinates', 'branch_company', 'order', 'is_active')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['coordinates'].initial = f"{self.instance.latitude}, {self.instance.longitude}"

    def clean_coordinates(self):
        parts = [p.strip() for p in self.cleaned_data['coordinates'].replace('，', ',').split(',')]
        try:
            lat, lng = (Decimal(p) for p in parts)
            if not (lat.is_finite() and lng.is_finite()):
                raise ValueError
        except (ValueError, ArithmeticError):
            raise forms.ValidationError('กรอกเป็น "Latitude, Longitude" เช่น 8.935915, 98.960906')
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            raise forms.ValidationError('Latitude ต้องอยู่ระหว่าง -90 ถึง 90 และ Longitude ระหว่าง -180 ถึง 180')
        six = Decimal('0.000001')
        return lat.quantize(six, rounding=ROUND_HALF_UP), lng.quantize(six, rounding=ROUND_HALF_UP)

    def save(self, commit=True):
        self.instance.latitude, self.instance.longitude = self.cleaned_data['coordinates']
        return super().save(commit)

class BaseVendorOriginAdmin(admin.ModelAdmin):
    form = BaseVendorOriginAdminForm
    list_display = ('name', 'latitude', 'longitude', 'branch_company', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'address')

class DistributorRuleGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'order')
    list_editable = ('order',)

class DistributorRuleAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'parent', 'children_mode', 'mandatory_group', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    list_filter = ('is_active', 'mandatory_group')
    search_fields = ('code', 'name')

class BaseSparesTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class BaseDepartmentAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['name']
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class BaseVatTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class UserProfileAdmin(ImportExportModelAdmin):
    resource_class = UserProfileResource

    formfield_overrides = {
        models.ManyToManyField: {'widget': CheckboxSelectMultiple},
    }
    autocomplete_fields = ['user','position','department']

    list_display = ['user','position','department'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    #list_editable = ['position','department']
    search_fields = ['user__first_name', 'user__last_name', 'position__name']
    readonly_fields = ('signature_preview',)

    def signature_preview(self, obj):
        return obj.signature_preview

    signature_preview.short_description = 'ลายเซ็น preview'
    signature_preview.allow_tags = True

class BaseUnitAdmin(ImportExportModelAdmin):
    search_fields = ['name']
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class BaseCreditAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class BaseDeliveryAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class ReceiveItemAdmin(ImportExportModelAdmin):
    list_display = ('item', 'quantity', 'unit','unit_price','price', 'rc_id')

class BasePermissionAdmin(ImportExportModelAdmin):
    list_display = ('codename','codename_th',)

class BaseVisibleAdmin(ImportExportModelAdmin):
    list_display = ('name',)

class BaseCMTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name','codename'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class RequisitionAdmin(ImportExportModelAdmin):
    formfield_overrides = {
        models.ManyToManyField: {'widget': CheckboxSelectMultiple},
    }

    list_display = ['ref_no', 'pr_ref_no', 'name','supplies_approve_user_name', 'organizer', 'branch_company']
    search_fields = ['ref_no', 'pr_ref_no', 'name__first_name','supplies_approve_user_name__first_name', 'organizer__first_name']

class RequisitionItemAdmin(RelatedFieldAdmin):
    autocomplete_fields = ['product',]
    list_display = ('requisit__ref_no','product_name','product__id','product')
    search_fields = ('requisit__ref_no','product_name','product__id','product__name')

class PurchaseRequisitionAdmin(RelatedFieldAdmin):
    list_display = ('ref_no', 'requisition__ref_no','purchase_user','approver_user','stockman_user', 'organizer')
    search_fields = ('ref_no', 'requisition__ref_no','purchase_user__first_name','approver_user__first_name','stockman_user__first_name', 'organizer__first_name')

class ComparisonPriceAdmin(RelatedFieldAdmin):
    autocomplete_fields = ['select_bidder', 'organizer', 'examiner_user', 'approver_user', 'special_approver_user']

    list_display = ('ref_no', 'created', 'po_ref_no','select_bidder','organizer')
    search_fields = ('ref_no', 'created', 'po_ref_no','select_bidder__name','organizer__first_name')

class ComparisonPriceDistributorAdmin(ImportExportModelAdmin):
    list_display = ['cp','distributor']
    search_fields = ['cp__ref_no','distributor__name']

class ComparisonPriceItemAdmin(RelatedFieldAdmin):
    list_display = ('bidder__cp__ref_no','bidder__distributor__name','item__product__id', 'item__product__name')
    search_fields = ('bidder__cp__ref_no','bidder__distributor__name','item__product__id', 'item__product__name')

class PurchaseOrderAdmin(RelatedFieldAdmin):
    autocomplete_fields = ['distributor', 'stockman_user', 'approver_user']

    list_display = ('ref_no', 'cp__ref_no','distributor', 'stockman_user')
    search_fields = ('ref_no', 'cp__ref_no','distributor__name', 'stockman_user__first_name')

class PurchaseOrderItemAdmin(ImportExportModelAdmin):
    list_display = ['po', 'item']
    search_fields = ['po__ref_no', 'item__product__id', 'item__product__name']

class DocumentAdmin(admin.ModelAdmin):
    list_display = ['id','doc_pdf'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BaseGradeAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BasePOTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    list_editable = ['name']

class BaseRepairTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name','rq_type'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['name','rq_type__name']

class BaseCarResource(resources.ModelResource):
    # export/import เป็นชื่อแทน id (ชื่อของทั้ง 3 ตาราง unique จึง import กลับด้วยชื่อได้)
    rq_type = fields.Field(
        column_name='rq_type',
        attribute='rq_type',
        widget=ForeignKeyWidget(BaseRequisitionType, 'name'))

    car_dep = fields.Field(
        column_name='car_dep',
        attribute='car_dep',
        widget=ForeignKeyWidget(BaseCarDepartment, 'name'))

    car_type = fields.Field(
        column_name='car_type',
        attribute='car_type',
        widget=ForeignKeyWidget(BaseCarType, 'name'))

    # export/import เป็นรหัสกลุ่ม (เช่น CRP)
    machine_group = fields.Field(
        column_name='machine_group',
        attribute='machine_group',
        widget=ForeignKeyWidget(BaseMachineGroup, 'code'))

    class Meta:
        model = BaseCar
        fields = ('id', 'code', 'name', 'rq_type', 'car_dep', 'car_type', 'machine_group', 'pm_round', 'start_year', 'brand', 'car_model')
        export_order = ('id', 'code', 'name', 'rq_type', 'car_dep', 'car_type', 'machine_group', 'pm_round', 'start_year', 'brand', 'car_model')

class BaseCarAdmin(ImportExportModelAdmin):
    autocomplete_fields = ['car_type',]
    resource_class = BaseCarResource

    list_display = ['id','code','name','rq_type', 'car_dep', 'car_type', 'machine_group', 'pm_round', 'start_year', 'brand', 'car_model']#แสดงรายการสินค้าในรูปแบบตาราง
    # car_dep เลือก "ว่าง" ได้ = รถที่ยังไม่ได้ตั้งแผนก (dashboard จัดไว้แท็บ "อื่นๆ")
    list_filter = ['car_dep', 'machine_group', 'car_type']
    list_select_related = ['rq_type', 'car_dep', 'car_type', 'machine_group']
    search_fields = ['code', 'name','rq_type__name', 'car_type__name', 'car_dep__name', 'machine_group__code', 'machine_group__name', 'brand', 'car_model']
    form = BaseCarAdminForm
    change_list_template = 'admin/stock/basecar/change_list.html'

    class Media:
        js = ('stock/js/basecar_machine_group.js',)

    def get_urls(self):
        custom_urls = [
            path(
                'unmatched/',
                self.admin_site.admin_view(self.unmatched_view),
                name='stock_basecar_unmatched',
            ),
        ]
        return custom_urls + super().get_urls()

    def unmatched_view(self, request):
        """remark ในโปรแกรมบัญชี Express ที่จับคู่กับรถไม่ได้ ให้รู้ว่าต้องตั้งค่ารถอะไรเพิ่ม"""
        from .unmatched_cars import collect_unmatched, suggest_car, summarize_by_remark

        # admin_view เช็คแค่ is_staff ต้องเช็คสิทธิ์ดู BaseCar ซ้ำเอง
        if not self.has_view_or_change_permission(request):
            raise PermissionDenied

        this_year = datetime.date.today().year
        try:
            year = int(request.GET.get('year') or this_year)
        except ValueError:
            year = this_year
        companies = list(BaseBranchCompany.objects.exclude(code='ALL').order_by('id'))
        company_id = request.GET.get('company') or ''

        rows, error = [], None
        try:
            rows = summarize_by_remark(collect_unmatched(f'{year}-01-01', f'{year}-12-31'))
        except Exception as exc:  # pg_db ต่อไม่ได้ ฯลฯ ให้หน้าเปิดได้และบอกสาเหตุ
            logger.exception('unmatched car remarks failed')
            error = 'ดูรายละเอียดใน log ของเซิร์ฟเวอร์'  # ไม่แสดงข้อความ exception (อาจมี host/user ของ pg_db)

        if company_id:
            rows = [r for r in rows if str(r['branch_company']) == company_id]
        names = {str(c.id): c.name for c in companies}
        add_url = reverse('admin:stock_basecar_add')
        map_url = reverse('admin:stock_basecarremarkmap_add')
        changelist_url = reverse('admin:stock_basecar_changelist')
        for row in rows:
            name, code = suggest_car(row['remark'])
            row['company_name'] = names.get(str(row['branch_company']), row['branch_company'])
            row['add_url'] = f"{add_url}?{urlencode({'name': name, 'code': code})}"
            row['map_url'] = f"{map_url}?{urlencode({'remark': row['remark']})}"
            row['search_url'] = f"{changelist_url}?{urlencode({'q': name})}"

        context = {
            **self.admin_site.each_context(request),
            'opts': self.model._meta,
            'title': 'รายการที่ยังจับคู่ทะเบียนรถ/เครื่องจักร/หน่วยงานไม่ได้',
            'rows': rows,
            'error': error,
            'year': year,
            'years': range(this_year, this_year - 4, -1),
            'companies': companies,
            'company_id': company_id,
            'repair_total': sum(r['repair_amount'] for r in rows),
            'oil_total': sum(r['oil_qty'] for r in rows),
            'no_dep_count': BaseCar.objects.filter(car_dep__isnull=True).count(),
            'no_dep_url': f'{changelist_url}?car_dep__isnull=True',
        }
        return TemplateResponse(request, 'admin/stock/basecar/unmatched.html', context)

class BaseBrokeTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['name']

class BaseRequisitionTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['name']

class BaseExpenseDepartmentAdmin(ImportExportModelAdmin):
    list_display = ['id','name', 'agency'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['name', 'agency__name']

class BaseAgencyAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['name']

class InvoiceAdmin(ImportExportModelAdmin):
    autocomplete_fields = ['bring_name','payer_name','car']
    list_display = ['ref_no', 'created', 'bring_name', 'payer_name', 'car', 'v_stamp'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    search_fields = ['ref_no', 'created', 'bring_name__first_name', 'payer_name__first_name', 'car']

class InvoiceItemAdmin(RelatedFieldAdmin):
    autocomplete_fields = ['item',]
    list_display = ('iv__ref_no','created' ,'quantity','unit','unit_price','price')
    search_fields = ('iv__ref_no','created' ,'quantity','unit','unit_price','price')

class RateDistributorAdmin(RelatedFieldAdmin):
    autocomplete_fields = ['distributor','organizer_user', 'po']

    list_display = ('id', 'po__ref_no', 'distributor', 'organizer_user')
    search_fields = ('id', 'po__ref_no', 'distributor__name', 'organizer_user__first_name')
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class BaseMATypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

class CarLogbookAdmin(ImportExportModelAdmin):
    autocomplete_fields = ['car','car_tail', 'name']

    list_display = ['ref_no', 'created', 'car', 'name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    search_fields = ('ref_no', 'name__first_name', 'car__name', 'car__code')

class MaintenanceAdmin(ImportExportModelAdmin):
    autocomplete_fields = ['car', 'name', 'approve_name', 'repair_type', 'repair_name', 'chief_name', 'organizer', 'distributor', 'contact_name', 'sender_name']

    list_display = ['ref_no', 'car','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า
    search_fields = ('ref_no', 'name__first_name', 'car__name', 'car__code')

class BaseCarTypeAdmin(ImportExportModelAdmin):
    list_display = ['id','name', 'default_machine_group'] #แสดงรายการสินค้าในรูปแบบตาราง
    list_editable = ['default_machine_group']
    list_filter = ['default_machine_group']
    search_fields = ['name',]

class BaseCarRemarkMapAdmin(admin.ModelAdmin):
    """remark ที่จับคู่อัตโนมัติไม่ได้ -> รถที่มีอยู่แล้ว (เพิ่มจากหน้า "รายการที่ยังจับคู่ไม่ได้" ได้)"""
    list_display = ['remark', 'car', 'car_code', 'note', 'updated_at']
    list_select_related = ['car']
    search_fields = ['remark', 'remark_key', 'car__code', 'car__name', 'note']
    autocomplete_fields = ['car']
    fields = ['remark', 'car', 'note']

    @admin.display(description='code', ordering='car__code')
    def car_code(self, obj):
        return obj.car.code

class BaseMachineGroupAdmin(ImportExportModelAdmin):
    list_display = ['id', 'code', 'name', 'color_swatch', 'sort_order', 'is_rental', 'is_machine']
    list_editable = ['sort_order', 'is_rental', 'is_machine']
    search_fields = ['code', 'name']

    @admin.display(description='สี')
    def color_swatch(self, obj):
        if not obj.color:
            return '-'
        return format_html('<span style="display:inline-block;width:14px;height:14px;background:{};'
                           'vertical-align:middle;border:1px solid #999"></span> {}', obj.color, obj.color)

class BaseCarDepartmentAdmin(ImportExportModelAdmin):
    list_display = ['id','name'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['name',]

class BaseJobCarDepAdmin(ImportExportModelAdmin):
    formfield_overrides = {
        models.ManyToManyField: {'widget': CheckboxSelectMultiple},
    }
    list_display = ['id','name', 'car_dep' , 'get_expense_dept'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['id', 'name', 'car_dep__name']

    def get_expense_dept(self, obj):
        return ", ".join([str(e) for e in obj.expense_dept.all()])
    get_expense_dept.short_description = "แผนกค่าใช้จ่าย"  # column name in admin

class BaseOrigStaAdmin(ImportExportModelAdmin):
    list_display = ['id','name',] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['id', 'name',]

class UserCarDepartmentAdmin(ImportExportModelAdmin):
    formfield_overrides = {
        models.ManyToManyField: {'widget': CheckboxSelectMultiple},
    }
    autocomplete_fields = ['user', 'car']

    list_display = ['user', 'car', 'in_comp'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['user__first_name', 'car__name', 'in_comp__code']

class ApproveCarDepartmentAdmin(ImportExportModelAdmin):
    formfield_overrides = {
        models.ManyToManyField: {'widget': CheckboxSelectMultiple},
    }
    autocomplete_fields = ['user',]
    list_display = ['id', 'user', 'get_car_dep', 'get_comp']
    search_fields = ['id', 'car_dep__name', 'branch_company__name']
    list_per_page = 20 #แสดงผล 20 รายการต่อ 1 หน้า

    def get_car_dep(self, obj):
        return ", ".join([str(e) for e in obj.car_dep.all()])
    get_car_dep.short_description = "แผนกทะเบียนรถ/เครื่องจักร/หน่วยงาน"  # column name in admin

    def get_comp(self, obj):
        return ", ".join([str(e) for e in obj.branch_company.all()])
    get_comp.short_description = "สิทธิการอนุมัติตามบริษัท"  # column name in admin

class PmRoundItemAdmin(ImportExportModelAdmin):
    autocomplete_fields = ['car']

    list_display = ['id','car', 'created', 'num_pm', 'ma_id', 'ma_ref_no'] #แสดงรายการสินค้าในรูปแบบตาราง
    search_fields = ['car__name', 'car__code', 'num_pm', 'ma_id', 'ma_ref_no']

class PushSubscriptionAdmin(admin.ModelAdmin):
    """ดูว่าใครเปิดรับแจ้งเตือนไว้บ้าง และ push ไปครั้งล่าสุดเมื่อไหร่

    ค่าทุกช่องที่เบราว์เซอร์เป็นคนออกให้ (endpoint, key) ตั้งเป็น readonly
    เพราะแก้ด้วยมือแล้ว push จะส่งไม่ออก และไม่มีทางกรอกเองให้ถูกอยู่แล้ว
    ใช้หน้านี้เพื่อดูสถานะกับลบ subscription ที่ไม่ต้องการเท่านั้น
    """

    list_display = ['id', 'user', 'short_endpoint', 'frequent_badge', 'last_pushed_count',
                    'last_pushed_at', 'short_user_agent', 'created']
    list_filter = ['frequent_badge', 'created', 'last_pushed_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'endpoint']
    autocomplete_fields = ['user']
    readonly_fields = ['endpoint', 'p256dh', 'auth', 'user_agent',
                       'last_pushed_count', 'last_pushed_at', 'created', 'update']
    ordering = ('-id',)

    def short_endpoint(self, obj):
        # endpoint ยาวมากจนตารางอ่านไม่รู้เรื่อง แสดงแค่โดเมนของ push service
        # ซึ่งพอบอกได้ว่าเป็นเครื่อง Android (fcm) หรือ iOS (apple)
        try:
            return obj.endpoint.split('/')[2]
        except IndexError:
            return obj.endpoint[:40]
    short_endpoint.short_description = 'push service'

    def short_user_agent(self, obj):
        return (obj.user_agent or '')[:60]
    short_user_agent.short_description = 'user agent'

    def has_add_permission(self, request):
        # subscription เกิดจากผู้ใช้กดอนุญาตบนเครื่องตัวเองเท่านั้น สร้างจาก admin ไม่ได้
        return False


admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
#admin.site.register(CartItem)
#admin.site.register(Cart)
#admin.site.register(OrderItem, OrderItemAdmin)
#admin.site.register(Order, OrderAdmin)
admin.site.register(Requisition, RequisitionAdmin)
admin.site.register(RequisitionItem, RequisitionItemAdmin)
admin.site.register(PurchaseRequisition, PurchaseRequisitionAdmin)
admin.site.register(PurchaseOrderItem, PurchaseOrderItemAdmin)
admin.site.register(PurchaseOrder, PurchaseOrderAdmin)
admin.site.register(ComparisonPrice, ComparisonPriceAdmin)
admin.site.register(ComparisonPriceDistributor, ComparisonPriceDistributorAdmin)
admin.site.register(ComparisonPriceItem, ComparisonPriceItemAdmin)
admin.site.register(BaseExpenses, BaseExpensesAdmin)
admin.site.register(BaseDepartment, BaseDepartmentAdmin)
admin.site.register(BaseApproveStatus, BaseApproveStatusAdmin)
admin.site.register(BaseUrgency, BaseUrgencyAdmin)
admin.site.register(Position, PositionAdmin)
admin.site.register(PositionBasePermission, PositionBasePermissionAdmin)
admin.site.register(BasePermission, BasePermissionAdmin)
admin.site.register(UserProfile, UserProfileAdmin)
admin.site.register(BaseDistributorType, BaseDistributorTypeAdmin)
admin.site.register(BaseDistributorGenre, BaseDistributorGenreAdmin)
admin.site.register(BaseAffiliatedCompany, BaseAffiliatedCompanyAdmin)
admin.site.register(BaseBranchCompany, BaseBranchCompanyAdmin)
admin.site.register(BasePrefix, BasePrefixAdmin)
admin.site.register(Distributor, DistributorAdmin)
admin.site.register(DistributorCandidate, DistributorCandidateAdmin)
admin.site.register(BaseVendorOrigin, BaseVendorOriginAdmin)
admin.site.register(DistributorRuleGroup, DistributorRuleGroupAdmin)
admin.site.register(DistributorRule, DistributorRuleAdmin)
admin.site.register(BaseVatType, BaseVatTypeAdmin)
admin.site.register(BaseUnit, BaseUnitAdmin)
admin.site.register(BaseCredit, BaseCreditAdmin)
admin.site.register(BaseSparesType, BaseSparesTypeAdmin)
admin.site.register(BaseDelivery, BaseDeliveryAdmin)
admin.site.register(BaseVisible, BaseVisibleAdmin)
admin.site.register(ReceiveItem, ReceiveItemAdmin)
admin.site.register(BaseCMType, BaseCMTypeAdmin)
admin.site.register(BaseAddress, BaseAddressAdmin)
admin.site.register(BranchCompanyBaseAdress, BranchCompanyBaseAdressAdmin)
admin.site.register(BaseIsoCode, BaseIsoCodeAdmin)
admin.site.register(Document, DocumentAdmin)
admin.site.register(BaseGrade, BaseGradeAdmin)
admin.site.register(BasePOType, BasePOTypeAdmin)
admin.site.register(BaseRepairType, BaseRepairTypeAdmin)
admin.site.register(BaseCar, BaseCarAdmin)
admin.site.register(BaseCarRemarkMap, BaseCarRemarkMapAdmin)
admin.site.register(BaseBrokeType, BaseBrokeTypeAdmin)
admin.site.register(BaseRequisitionType, BaseRequisitionTypeAdmin)
admin.site.register(BaseExpenseDepartment, BaseExpenseDepartmentAdmin)
admin.site.register(BaseAgency, BaseAgencyAdmin)
admin.site.register(Invoice, InvoiceAdmin)
admin.site.register(InvoiceItem, InvoiceItemAdmin)
admin.site.register(RateDistributor, RateDistributorAdmin)
admin.site.register(BaseMAType, BaseMATypeAdmin)
admin.site.register(CarLogbook, CarLogbookAdmin)
admin.site.register(Maintenance, MaintenanceAdmin)
admin.site.register(BaseCarType, BaseCarTypeAdmin)
admin.site.register(BaseMachineGroup, BaseMachineGroupAdmin)
admin.site.register(BaseCarDepartment, BaseCarDepartmentAdmin)
admin.site.register(BaseJobCarDep, BaseJobCarDepAdmin)
admin.site.register(BaseOrigSta, BaseOrigStaAdmin)
admin.site.register(UserCarDepartment, UserCarDepartmentAdmin)
admin.site.register(ApproveCarDepartment, ApproveCarDepartmentAdmin)
admin.site.register(PmRoundItem, PmRoundItemAdmin)
admin.site.register(PushSubscription, PushSubscriptionAdmin)


class UserResource(resources.ModelResource):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name',
                  'is_staff', 'is_active', 'is_superuser', 'date_joined', 'last_login')
        export_order = fields


class UserAdmin(ImportExportModelAdmin, DjangoUserAdmin):
    resource_classes = [UserResource]
    list_display = ('user_id',) + DjangoUserAdmin.list_display
    list_display_links = ('username',)

    @admin.display(ordering='id', description='User ID')
    def user_id(self, obj):
        return obj.id


admin.site.unregister(User)
admin.site.register(User, UserAdmin)

from stock.models import DocumentChangeLog


@admin.register(DocumentChangeLog)
class DocumentChangeLogAdmin(admin.ModelAdmin):
    """log การแก้ไขใบเปรียบเทียบราคา / ใบสั่งซื้อ ดูได้อย่างเดียว"""
    list_display = ('created', 'doc_type', 'doc_ref_no', 'model_name', 'object_id', 'action', 'user', 'changed_fields')
    list_filter = ('doc_type', 'action', 'model_name', 'created')
    search_fields = ('doc_ref_no', '=doc_id', 'user__username', 'user__first_name', 'object_repr')
    date_hierarchy = 'created'
    list_select_related = ('user',)
    readonly_fields = ('created', 'doc_type', 'doc_id', 'doc_ref_no', 'model_name', 'object_id', 'object_repr', 'action', 'user', 'path', 'changes_table')
    exclude = ('changes',)

    @admin.display(description='ช่องที่เปลี่ยน')
    def changed_fields(self, obj):
        return ', '.join((obj.changes or {}).keys())

    @admin.display(description='ข้อมูลที่เปลี่ยน')
    def changes_table(self, obj):
        rows = []
        for field, value in (obj.changes or {}).items():
            if isinstance(value, dict) and 'old' in value:
                rows.append((field, value.get('old'), value.get('new')))
            elif obj.action == 'delete':
                #ลบ: เก็บข้อมูลก่อนลบไว้เป็นค่าเดิม
                rows.append((field, value, ''))
            else:
                rows.append((field, '', value))
        if not rows:
            return '-'
        return format_html(
            '<table><tr><th>ช่อง</th><th>ค่าเดิม</th><th>ค่าใหม่</th></tr>{}</table>',
            format_html_join('', '<tr><td>{}</td><td>{}</td><td>{}</td></tr>', rows),
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from stock.models import MarketOilPriceDaily, MarketOilPriceMonthly, PoSpendType, PoSpendTypeCategory


@admin.register(PoSpendType)
class PoSpendTypeAdmin(admin.ModelAdmin):
    """ประเภทค่าใช้จ่ายที่ Mine PO Spend Dashboard แสดง (code ใช้เลือกสีกราฟใน dashboard)"""
    list_display = ('sort_order', 'code', 'name', 'is_oil')
    list_display_links = ('code',)
    list_editable = ('sort_order', 'name', 'is_oil')


@admin.register(PoSpendTypeCategory)
class PoSpendTypeCategoryAdmin(admin.ModelAdmin):
    """จับคู่กลุ่มสินค้า → ประเภทค่าใช้จ่าย เลือกประเภทในตารางแล้วกดบันทึกทีเดียวได้ทั้งหน้า"""
    list_display = ('category', 'spend_type')
    list_editable = ('spend_type',)
    list_filter = ('spend_type',)  # มีตัวเลือก "ว่าง" ไว้หากลุ่มที่ยังไม่จับคู่
    search_fields = ('category__name',)
    list_select_related = ('category', 'spend_type')
    list_per_page = 200

    def changelist_view(self, request, extra_context=None):
        #กลุ่มสินค้าที่เพิ่มทีหลังยังไม่มีแถวจับคู่ สร้างให้ก่อนแสดงรายการ
        missing = Category.objects.filter(po_spend_type_map__isnull=True)
        PoSpendTypeCategory.objects.bulk_create([PoSpendTypeCategory(category=c) for c in missing])
        return super().changelist_view(request, extra_context)


@admin.register(MarketOilPriceDaily)
class MarketOilPriceDailyAdmin(admin.ModelAdmin):
    """ราคาที่ดึงจาก API บางจากวันละครั้ง (manage.py fetch_oil_price)"""
    list_display = ('date', 'product_name', 'price', 'fetched_at')
    date_hierarchy = 'date'
    readonly_fields = ('fetched_at',)


@admin.register(MarketOilPriceMonthly)
class MarketOilPriceMonthlyAdmin(admin.ModelAdmin):
    """ค่าเฉลี่ยรายเดือนที่ dashboard ใช้ ติ๊ก "กรอกเอง" เมื่อกรอกหรือแก้ราคาเอง ระบบจะไม่คำนวณทับ"""
    list_display = ('month_label', 'price', 'days', 'is_manual', 'updated')
    list_filter = ('is_manual',)
    readonly_fields = ('updated',)

    @admin.display(description='เดือน', ordering='month')
    def month_label(self, obj):
        return obj.month.strftime('%Y-%m')
