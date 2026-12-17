from decimal import Decimal
from dis import dis
from multiprocessing import context
import numbers
from pickletools import decimalnl_short
import re
# from typing import cast
from unicodedata import decimal, numeric
from urllib import response
from django import forms
from django import http
from django.core import paginator
from django.db.models.fields import NullBooleanField
from django.db.models.query import QuerySet
from django.http import request, HttpResponseRedirect, HttpResponse ,JsonResponse, HttpResponseNotAllowed, StreamingHttpResponse, HttpResponseForbidden, HttpResponseBadRequest
from django.shortcuts import redirect, render, get_object_or_404
from stock.models import BaseAffiliatedCompany, BaseBranchCompany, BaseDepartment, BaseSparesType, BaseUnit, BaseUrgency, Category, Distributor, Position, Product, Cart, CartItem, Order, OrderItem, PurchaseOrder, PurchaseRequisition, Receive, ReceiveItem, Requisition, RequisitionItem, CrudUser, BaseApproveStatus, UserProfile,PositionBasePermission, PurchaseOrderItem,ComparisonPrice, ComparisonPriceItem, ComparisonPriceDistributor, BasePermission, BaseVisible, BranchCompanyBaseAdress, RateDistributor, BasePOType, BaseCar, BaseRepairType, Invoice, InvoiceItem, BaseExpenseDepartment, ExOESTND, ExOESTNH, ExOEINVH, ExOEINVD, Maintenance, BaseMAType, CarLogbook, UserCarDepartment, BaseJobCarDep, ApproveCarDepartment, PmRoundItem, ExAPTRNH, BaseCarDepartment, BaseCarType , Distributor, DistributorCandidate, DistributorForm, BaseVatType, BaseDistributorType, BaseDistributorGenre, PLACE_SOURCE_MANUAL, BasePrefix, BaseCredit, BaseVendorOrigin, PushSubscription
from stock.forms import SignUpForm, RequisitionForm, RequisitionItemForm, PurchaseRequisitionForm, UserProfileForm, PurchaseOrderForm, PurchaseOrderPriceForm, ComparisonPriceForm, CPDModelForm, CPDForm, CPSelectBidderForm, PurchaseOrderFromComparisonPriceForm, ReceiveForm, ReceivePriceForm, PurchaseOrderReceiptForm, RequisitionMemorandumForm, PurchaseRequisitionAddressCompanyForm, ComparisonPriceAddressCompanyForm, PurchaseOrderAddressCompanyForm, PurchaseOrderCancelForm, RateDistributorForm, PurchaseRequisitionOrganizerForm, MaintenanceForm, CarLogbookForm, RoiCarLogbookForm, CrMaintenanceForm, CPCancelForm
from django.contrib.auth.models import Group,User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, authenticate, logout
from django.core.paginator import Paginator, EmptyPage, InvalidPage
from django.contrib.auth.decorators import login_required, permission_required 
from django.views.decorators.http import require_http_methods, require_POST
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.conf import settings
from django.views.generic import ListView, View, TemplateView, DeleteView
from django.template.loader import render_to_string
from django.urls import reverse
from .filters import ComparisonPriceFilter, RequisitionFilter, PurchaseRequisitionFilter, PurchaseOrderFilter,ComparisonPriceFilter, ReceiveFilter, PurchaseOrderItemFilter, RateDistributorFilter, DistributorFilter, InvoidFilter, ExOESTNHFilter, ExOEINVHFilter, MaintenanceFilter, CarLogbookFilter, AllDetailsFilter, annotate_item_receive
from .forms import PurchaseOrderItemFormset, PurchaseOrderItemModelFormset, PurchaseOrderItemInlineFormset, CPitemFormset, CPitemInlineFormset, ReceiveItemForm, RequisitionItemModelFormset, ReceiveItemInlineFormset
from django.forms import inlineformset_factory
import stripe, logging, datetime
import requests
import time
from django.db.models import Prefetch, Sum, Max, Min
from .resources import ReceiveItemResource, DistributorResource
from .carlog_anomaly import detect_carlog_anomalies, default_scope as anomaly_default_scope, DEFAULT_DAYS as ANOMALY_DEFAULT_DAYS
from .car_match import build_car_maps, normalize_text, resolve_car
from .meter_hours import meter_hours_by_car_month
from .unmatched_cars import collect_unmatched
from .exp_car import maintenance_cars, resolve_exp_car
from .exp_repair_docs import collect_repair_docs
from .exp_issue_summary import collect_issue_lines, collect_issue_summary
from .maintenance_process import collect_maintenance_process
from .carlog_jobs import collect_carlog_jobs, collect_last_miles
from .po_spend_summary import collect_po_spend_summary
from .po_follow_cp import cp_final_approver, selected_cpd, cp_special_approver_users,sole_special_approver, cp_fully_approved, po_matches_cp, settle_waiting_pos, submit_po_follow_cp, cp_blocked, po_can_follow_cp_approval, po_has_receipt
from . import po_spend_settings
from .oil_price import OilPriceError, ensure_today_price, fetch_today, product_name as oil_price_product_name
from stock.models import MarketOilPriceDaily, PoSpendType, BaseMachineGroup
from tablib import Dataset
from django.db.models import Q
from django.core.cache import cache
from django.core.exceptions import FieldDoesNotExist
import json
from django.core.serializers import serialize
from django.db.models import Count, Avg
import xlwt
from django.db.models import F, Func, Value, CharField,When, Q, Case, ExpressionWrapper, IntegerField
from django.views.decorators.cache import cache_control, never_cache
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import pandas as pd
from django_pandas.io import read_frame
from django.db.models.functions import Round, Concat, Coalesce, TruncMonth
from django.contrib import messages
import string
from openpyxl import Workbook
from openpyxl.styles import Border, Side, Alignment
from django.db.models import Avg
from datetime import date, timedelta
from django.utils.timezone import is_aware, make_naive, make_aware
from django.db import models, connections, transaction
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework import generics, viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination

from .tokens import create_jwt_pair_for_user
from stock.serializers import SignUpSerializer, PurchaseOrderSerializer, PurchaseOrderItemSerializer, BaseCarSerializer, UserCarDepartmentSerializer, BaseCarDepartmentSerializer, BaseCarTypeSerializer, BaseRepairTypeSerializer, ExpBaseCarSerializer, BaseMachineGroupSerializer
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from django.db.models import OuterRef, Subquery, Exists
from django.utils import timezone
import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from django.db.models.functions import ExtractMonth, ExtractYear, Concat, Cast, NullIf
import openpyxl
from openpyxl.styles import PatternFill, Alignment, Font, Color, NamedStyle, Side, Border
from openpyxl.utils import get_column_letter
from collections import defaultdict
from itertools import groupby
from operator import itemgetter
from dateutil.rrule import rrule, MONTHLY
import os
from openpyxl.drawing.image import Image as XLImage
import qrcode
from io import BytesIO
from django.core.files import File
from PIL import Image, ImageDraw, ImageOps
from django.views.decorators.csrf import csrf_exempt
from django.core.exceptions import ObjectDoesNotExist
from dateutil.rrule import rrule, MONTHLY

#ค้นหารหัสวัสดุ/อุปกรณ์ (Select2) ด้วยรหัสหรือชื่อสินค้า: ทุกคำที่พิมพ์ต้องตรงกับรหัสหรือชื่อ, รหัสที่ตรง/ขึ้นต้นด้วยคำค้นขึ้นก่อน
#แบ่งหน้าละ 30 รายการ (Select2 โหลดหน้าถัดไปเมื่อเลื่อนลงสุด) เพื่อให้ค้นเจอทุกรายการแม้คำค้นจะกว้าง
#ชื่อสินค้าค้นแบบสะกดคล้ายกันได้ด้วย เช่น พิมพ์ "สาย" เจอ "ศาย", "สต็อก" เจอ "สต็อค"/"สตอก" (ชื่อที่สะกดตรงเป๊ะขึ้นก่อน)
from .filter_suggest import filter_suggest_response
from .thai_search import THAI_SIMILAR_GROUPS, thai_similar_pattern

@login_required(login_url='signIn')
def product_search(request):
    term = request.GET.get('q', '').strip()
    if not term:
        return JsonResponse({'results': [], 'pagination': {'more': False}, 'total': 0})

    try:
        page = max(int(request.GET.get('page', 1)), 1)
    except ValueError:
        page = 1
    page_size = 30

    q = Q()
    exact_q = Q()
    hl = []  #regex สำหรับไฮไลต์คำที่เจอในหน้าเว็บ (รวมตัวสะกดคล้าย)
    for word in term.split():
        exact = Q(id__icontains=word) | Q(name__icontains=word)
        exact_q &= exact
        pattern = thai_similar_pattern(word)
        q &= (exact | Q(name__iregex=pattern)) if pattern else exact
        hl.append(pattern or re.escape(word))

    #regex สะกดคล้ายต้องสแกนทั้งตาราง (ส่วนที่ช้าที่สุด) จึงค้นครั้งเดียว: ดึงรหัส+ลำดับของที่เจอทั้งหมด
    #แล้วนับจำนวน/ตัดหน้าใน Python แทนการ count() แยกอีกรอบ จากนั้นดึงชื่อ/หน่วยเฉพาะหน้าที่แสดง
    ranked = list(Product.objects.filter(q)
                  .annotate(rank=Case(
                      When(id__iexact=term, then=Value(0)),
                      When(id__istartswith=term, then=Value(1)),
                      When(exact_q, then=Value(2)),
                      default=Value(3),
                      output_field=IntegerField()))
                  .order_by('rank', 'id')
                  .values_list('id', 'rank'))
    total = len(ranked)
    start = (page - 1) * page_size
    page_rows = ranked[start:start + page_size]
    info = {p['id']: p for p in Product.objects.filter(id__in=[pid for pid, _ in page_rows])
                                               .values('id', 'name', 'unit__name')}

    results = [{
        'id': info[pid]['id'],
        'text': f"{info[pid]['id']} : {info[pid]['name'].strip()}",
        'name': info[pid]['name'].strip(),
        'unit': info[pid]['unit__name'] or '',
        'similar': rank == 3,  #เจอเพราะสะกดคล้าย (ไม่ตรงเป๊ะ) → หน้าเว็บแสดงป้าย "ชื่อคล้าย"
    } for pid, rank in page_rows if pid in info]
    return JsonResponse({
        'results': results,
        'pagination': {'more': start + page_size < total},
        'total': total,
        'hl': hl,
    })

#ใช้ในระบบงาน ค้นหาด้วย code or name
@login_required(login_url='signIn')
def car_search(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        search_term = request.GET.get('q', '')
        rq_type = request.GET.getlist('rq_type[]') or request.GET.getlist('rq_type')


        from django.db.models import Case, When, Value, IntegerField
        from django.db.models.functions import Replace

        def _norm(s):
            return s.replace('-', '').replace(' ', '')

        cars = BaseCar.objects.filter(Q(rq_type__in = rq_type) | Q(rq_type = 4))

        #ค้นหาได้หลายคำ (ทุกคำต้องเจอใน code หรือ ชื่อ) และไม่สนขีด/ช่องว่าง เช่น 701234 เจอ 70-1234
        terms = search_term.split()
        if terms:
            cars = cars.annotate(
                code_n = Replace(Replace('code', Value('-'), Value('')), Value(' '), Value('')),
                name_n = Replace(Replace('name', Value('-'), Value('')), Value(' '), Value('')),
            )
            for t in terms:
                tn = _norm(t)
                cond = Q(code__icontains = t) | Q(name__icontains = t)
                if tn:
                    cond |= Q(code_n__icontains = tn) | Q(name_n__icontains = tn)
                cars = cars.filter(cond)

            #เรียงที่ตรงที่สุดขึ้นก่อน: code ตรงทั้งหมด > code ขึ้นต้นด้วย > ชื่อขึ้นต้นด้วย > อื่นๆ
            first = search_term.strip()
            cars = cars.annotate(rank = Case(
                When(code__iexact = first, then = Value(0)),
                When(code__istartswith = first, then = Value(1)),
                When(name__istartswith = first, then = Value(2)),
                default = Value(3),
                output_field = IntegerField(),
            )).order_by('rank', 'code')
        else:
            cars = cars.order_by('code')

        cars = cars.select_related('car_dep', 'car_type')[:50]
        results = []
        for car in cars:
            results.append({
                'id': car.id,
                'text': f"{car.code} : {car.name}",
                'code': car.code or '',
                'name': car.name or '',
                'dep': car.car_dep.name if car.car_dep else '',
                'car_type': car.car_type.name if car.car_type else '',
            })
        return JsonResponse({'results': results})
    return JsonResponse({'results': []})

def findCompanyIn(request):
    code = request.session.get('company_code', 'ALL')

    #หาหน้าต่างการมองเห็นบริษัททั้งหมดของ user
    user_profile = UserProfile.objects.get(user = request.user.id)

    #ถ้า code == "ALL" return all company than user have permision 
    #ถ้า code != "ALL" return code that user have permision
    

    # all Branch than user have permision
    company_all = BaseBranchCompany.objects.filter(userprofile = user_profile).values('code')
    if code == "ALL":
        company_in = company_all
    else:
        company_in = BaseBranchCompany.objects.filter(code = code).values('code')
    return company_in

def set_border(ws, side=None, blank=True):
    wb = ws._parent
    side = side if side else Side(border_style='thin', color='000000')
    for cell in ws._cells.values():
        cell.border = Border(top=side, bottom=side, left=side, right=side)


#check error id 23-05-2023
def has_only_en(name):
    char_set = string.ascii_letters + string.digits + "-"
    return all((True if x in char_set else False for x in name))

def _transfer_product(old_product, new_product_id, keep_qr_code=False):
    """สร้างรหัสสินค้าใหม่จากรหัสเก่า ย้ายรายการในใบขอเบิกไปรหัสใหม่ แล้วลบรหัสเก่า -> สินค้ารหัสใหม่"""
    new_product = Product.objects.create(
        id = new_product_id,
        name = old_product.name + "(*)",
        unit = old_product.unit,
        slug = new_product_id.replace('-', "I"),
        description = old_product.description,
        price = old_product.price,
        category = old_product.category,
        image = old_product.image,
        stock = old_product.stock,
        available = old_product.available,
        created = old_product.created,
        update = old_product.update,
        affiliated = old_product.affiliated,
        # รหัสชั่วคราว: ใช้ QR เดิมไปก่อน ไม่ต้องสร้างไฟล์ QR ของรหัสที่จะลบทิ้ง
        qr_code = old_product.qr_code if keep_qr_code else None,
    )
    #ย้ายสินค้าในใบขอเบิกไปรหัสสินค้าใหม่
    for i in RequisitionItem.objects.filter(product = old_product):
        i.product = new_product
        i.save()
    old_product.delete()
    #แก้ชื่อ new_product
    new_product.name = new_product.name[:-3]
    new_product.save()
    return new_product

#button New โอน 23-05-2023
def newOld(old_product_id, new_product_id):
    alertStr = None
    alertType = None
    old_product_id = (old_product_id or "").strip()
    new_product_id = (new_product_id or "").strip().upper()  # รหัสสินค้าใหม่เป็นตัวพิมพ์ใหญ่เสมอ

    if not new_product_id:
        alertStr = "กรุณากรอกรหัสสินค้าใหม่"
        alertType = messages.WARNING
    elif not has_only_en(new_product_id): #เช็คตัวอักษรภาษาไทยในรหัส
        alertStr = "รหัสสินค้าใหม่ ("+ str(new_product_id) +") ใช้ได้เฉพาะตัวอักษรภาษาอังกฤษ A-Z ตัวเลข 0-9 และขีด - เท่านั้น ไม่สามารถ new โอนได้"
        alertType = messages.WARNING
    elif new_product_id.find('O-') != -1 : #เช็ค O- ในรหัส
        alertStr = "รหัสสินค้าใหม่ XX-XO-001 ต้องเป็น XX-X0-001 (ขีดเอ็กซ์โอ ต้องเป็น ขีดเอ็กซ์ศูนย์) ไม่สามารถ new โอนได้"
        alertType = messages.WARNING
    else:
        # DB เทียบรหัสแบบไม่สนตัวพิมพ์เล็ก/ใหญ่ (collation *_ci): "nt-g0-151" กับ "NT-G0-151" คือแถวเดียวกัน
        old_product = Product.objects.filter(id = old_product_id).first()
        if old_product is None:
            alertStr = "ไม่มีรหัสสินค้าเก่าในระบบ ไม่สามารถ new โอนได้"
            alertType = messages.WARNING
        elif old_product.id == new_product_id:
            alertStr = "รหัสสินค้า '" + str(new_product_id) + "' เป็นตัวพิมพ์ใหญ่อยู่แล้ว ไม่ต้อง new โอน"
            alertType = messages.INFO
        elif old_product.id.upper() != new_product_id and Product.objects.filter(id = new_product_id).exists():
            alertStr = "มีรหัสสินค้าใหม่อยู่แล้ว '" +str(new_product_id)+ "' ไม่สามารถ new โอนได้"
            alertType = messages.WARNING
        else:
            stored_old_id = old_product.id  # รหัสตามที่เก็บใน DB (อาจเป็นตัวเล็ก) delete() จะล้าง id ทิ้ง
            from django.db import transaction
            with transaction.atomic():
                if old_product.id.upper() == new_product_id:
                    # เปลี่ยนแค่ตัวเล็กเป็นตัวใหญ่: DB มองว่าเป็นรหัสเดียวกัน สร้างรหัสใหม่ทับไม่ได้
                    # จึงโอนไปรหัสชั่วคราวก่อน แล้วค่อยโอนกลับมาเป็นรหัสตัวใหญ่
                    import uuid
                    temp_product = _transfer_product(old_product, f"TMP-{uuid.uuid4().hex}", keep_qr_code=True)
                    new_product = _transfer_product(temp_product, new_product_id)
                else:
                    new_product = _transfer_product(old_product, new_product_id)
            # Create product QR code
            create_product_qr(new_product)

            alertStr = "new โอน รหัสสินค้า '"+ str(stored_old_id) + "' เป็น '"+ str(new_product_id)+ "' สำเร็จแล้ว"
            alertType = messages.SUCCESS
    return alertType,alertStr

#button Change Exist 23-05-2023
def changeExist(old_product_id, new_product_id):
    alertStr = None
    alertType = None
    try:
        #หารหัสเก่า
        old_product = Product.objects.get(id = old_product_id)
        #หารหัสใหม่
        new_product = Product.objects.get(id = new_product_id)
        if old_product and new_product:
            try:
                #ย้ายสินค้าในใบขอเบิกไปรหัสสินค้าใหม่
                r_item = RequisitionItem.objects.filter(product__id = old_product.id)
                for i in r_item:
                    i.product = new_product
                    i.save()
                #หลังจากย้ายสินค้าไปรหัสใหม่
                af_item = RequisitionItem.objects.filter(product__id = old_product.id).count()
                if af_item < 1:
                    old_product.delete()

                    alertStr = "เปลี่ยนรหัสสินค้าจาก '"+ str(old_product_id) + "' เป็น '"+ str(new_product_id)+ "' สำเร็จแล้ว"
                    alertType = messages.SUCCESS
            except Exception as e:
                # Log the error for debugging purposes
                print(f"Error in changeExist function: {e}")
                alertStr = "เกิดข้อผิดพลาดในการเปลี่ยนรหัสสินค้า"
                alertType = messages.ERROR
                return alertType, alertStr

    except Product.DoesNotExist:
        alertStr = "ไม่มีรหัสสินค้าในระบบ ไม่สามารถเปลี่ยนรหัสสินค้าได้"
        alertType = messages.WARNING
    except Exception as e:
        # Handle any other unexpected errors
        print(f"Unexpected error in changeExist function: {e}")
        alertStr = "เกิดข้อผิดพลาดที่ไม่คาดคิดในการเปลี่ยนรหัสสินค้า"
        alertType = messages.ERROR
    return alertType,alertStr

#button New โอน 17-06-2024
def newOldDistributor(old_distributor_id, new_distributor_id):
    alertStr = None
    alertType = None

    try:
        #หารหัสใหม่
        have_new_distributor_id = Distributor.objects.get(id = new_distributor_id)
        if have_new_distributor_id:
            alertStr = "มีรหัสผู้จัดจำหน่ายใหม่อยู่แล้ว'" +str(new_distributor_id)+ "' ไม่สามารถ new โอนได้"
            alertType = messages.WARNING
    except Distributor.DoesNotExist:
        try:
            old_distributor = Distributor.objects.get(id = old_distributor_id)

            #สร้างรหัสสินค้าใหม่
            if old_distributor and new_distributor_id:
                obj = Distributor.objects.create(
                    id = new_distributor_id,
                    prefix = old_distributor.prefix,
                    name = old_distributor.name + "(*)",
                    type = old_distributor.type,
                    genre = old_distributor.genre,
                    credit = old_distributor.credit,
                    vat_type = old_distributor.vat_type,
                    discount = old_distributor.discount,
                    credit_limit = old_distributor.credit_limit,
                    account_number = old_distributor.account_number,
                    address = old_distributor.address,
                    tel = old_distributor.tel,
                    payment = old_distributor.payment,
                    contact = old_distributor.contact,
                    affiliated = old_distributor.affiliated,
                    tex = old_distributor.tex,
                    fax = old_distributor.fax,
                    registration_pdf = old_distributor.registration_pdf,
                    created = old_distributor.created
                )
                obj.save()

                try:
                    #ย้ายผู้จัดจำหน่ายในใบเปรียบเทียบไปรหัสผู้จัดจำหน่ายใหม่
                    ###### 1 ######
                    cp = ComparisonPrice.objects.filter(select_bidder = old_distributor)
                    cp.update(select_bidder = new_distributor_id)

                except ComparisonPrice.DoesNotExist:
                    pass

                try:
                    #ย้ายผู้จัดจำหน่ายในใบสั่งซื้อไปรหัสผู้จัดจำหน่ายใหม่
                    ###### 2 ######
                    po = PurchaseOrder.objects.filter(distributor = old_distributor)
                    po.update(distributor = new_distributor_id)
                    
                except PurchaseOrder.DoesNotExist:
                    pass

                try:
                    #ย้ายผู้จัดจำหน่ายในการเปรียบเทียบผู้จัดจำหน่ายไปรหัสผู้จัดจำหน่ายใหม่
                    ###### 3 ######
                    cpd = ComparisonPriceDistributor.objects.filter(distributor = old_distributor)
                    cpd.update(distributor = new_distributor_id)
                    
                except ComparisonPriceDistributor.DoesNotExist:
                    pass

                try:
                    #ย้ายผู้จัดจำหน่ายในประเมินร้านค้าไปรหัสผู้จัดจำหน่ายใหม่
                    ###### 4 ######
                    rd = RateDistributor.objects.filter(distributor = old_distributor)
                    rd.update(distributor = new_distributor_id)
                    
                except RateDistributor.DoesNotExist:
                    pass

                #หลังจากย้ายผู้จัดจำหน่ายไปรหัสใหม่ ลบรหัสเก่า
                af_cp = ComparisonPrice.objects.filter(select_bidder__id = old_distributor.id).count()
                af_po = PurchaseOrder.objects.filter(distributor__id = old_distributor.id).count()
                af_cpd = ComparisonPriceDistributor.objects.filter(distributor__id = old_distributor.id).count()
                af_rd = RateDistributor.objects.filter(distributor__id = old_distributor.id).count()

                new_distributor = Distributor.objects.get(id = new_distributor_id)
                if af_cp < 1 and af_po < 1 and af_cpd < 1 and af_rd < 1:
                    old_distributor.delete()

                    new_distributor.name =  new_distributor.name[:-3]
                    new_distributor.save()

                    alertStr = "new โอน รหัสผู้จัดจำหน่าย '"+ str(old_distributor_id) + "' เป็น '"+ str(new_distributor_id)+ "' สำเร็จแล้ว"
                    alertType = messages.SUCCESS
                    
        except Distributor.DoesNotExist:
            alertStr = "ไม่มีรหัสผู้จัดจำหน่ายเก่าในระบบ ไม่สามารถ new โอนได้"
            alertType = messages.WARNING
            pass
    return alertType,alertStr

def days_between(d1, d2):
    d1 = datetime.datetime.strptime(str(d1), "%Y-%m-%d").date()
    d2 = datetime.datetime.strptime(str(d2), "%Y-%m-%d").date()
    return abs((d2 - d1).days)

def days_between_nagative(d1, d2):
    d1 = datetime.datetime.strptime(str(d1), "%Y-%m-%d").date()
    d2 = datetime.datetime.strptime(str(d2), "%Y-%m-%d").date()
    return (d2 - d1).days

def years_between(d1, d2):
    d1 = datetime.datetime.strptime(str(d1), "%Y-%m-%d").date()
    d2 = datetime.datetime.strptime(str(d2), "%Y-%m-%d").date()
    return abs(d2.year - d1.year)

def convertDateBEtoBC(strDateBE):
    strYear = str(int(strDateBE[:4]) - 543)
    strDateBC = strYear + "-" + strDateBE[5:7] + "-" + strDateBE[8:10]
    return strDateBC

def normalize_to_ad(date_value):
    """Normalize a date/datetime/Timestamp/string to Gregorian (AD).

    Buddhist Era (BE) years (>= 2400) are converted to AD by subtracting 543.
    Values already in AD are returned unchanged. Returns None for null/invalid input.
    """
    if date_value is None or date_value == '':
        return None

    if isinstance(date_value, str):
        try:
            date_value = datetime.datetime.strptime(date_value[:10], "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return None
    elif hasattr(date_value, 'to_pydatetime'):
        date_value = date_value.to_pydatetime()

    if isinstance(date_value, datetime.datetime):
        date_value = date_value.date()

    if not isinstance(date_value, datetime.date):
        return None

    if date_value.year >= 2400:
        try:
            return date_value.replace(year=date_value.year - 543)
        except ValueError:
            return None

    return date_value

def calculateDurationRate(receive_update, due_receive_update):
    dateDelay = days_between_nagative(receive_update, due_receive_update)
    duration_rate = None

    if dateDelay < -30:
        duration_rate = 1
    elif -30 <= dateDelay <= -8:
        duration_rate = 2
    elif -7 <= dateDelay <= -1:
        duration_rate = 3
    elif dateDelay >= 0:
        duration_rate = 4
    return duration_rate

def calculateTotalRate(price_rate, quantity_rate, duration_rate, service_rate, safety_rate):
    total_rate  = None
    total_rate = (price_rate*5) + (quantity_rate*5) + (duration_rate*5) + (service_rate*5) + (safety_rate*5)
    return total_rate

def calculateGradeRate(total_rate):
    grade_rate = None

    if 90 <= total_rate <= 100:
        grade_rate = 1
    elif 80 <= total_rate <= 89:
        grade_rate = 2
    elif 70 <= total_rate <= 79:
        grade_rate = 3
    elif 60 <= total_rate <= 69:
        grade_rate = 4
    elif total_rate < 60:
        grade_rate = 5

    return grade_rate

# Create your views here.
@login_required(login_url='signIn')
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def index(request, category_slug = None):
    try:
        active = request.session.get('company_code', 'ALL')
    except:
        user_profile = UserProfile.objects.get(user = request.user.id)
        company = BaseBranchCompany.objects.filter(userprofile = user_profile).first()
        active = company.code
        request.session['company'] = company.affiliated.name_sh
        request.session['company_code'] = company.code
    '''
    catalogy show สินค้า
    '''

    products = None
    categories_page = None
    if category_slug != None :
        categories_page = get_object_or_404(Category, slug = category_slug) #เช็ค 404 คือเช็คว่ามีค่ามาไหม
        #products = Product.objects.all().filter(category = categories_page, available=True, affiliated =  company.affiliated) #ดึงข้อมูล Product จาก db ทั้งหมดโดยที่ available=True
        products = Product.objects.all().filter(category = categories_page, available=True)
    else :
        #products = Product.objects.all().filter(available=True, affiliated =  company.affiliated) #ดึงข้อมูล Product จาก db ทั้งหมดโดยที่ available=True
        products = Product.objects.all().filter(available=True)
    
    paginator = Paginator(products,20) #หมายถึงให้แสดงสินค้า 4 ต่อ 1 หน้า
    try:
        page = int(request.GET.get('page', '1')) #กำหนดหมายเลขหน้าแรกเปน str แล้วแปลงเปน int
    except:
        page = 1 #กำหนดหมายเลขหน้าเริ่มแรกเปน 1

    #กำหนดจำนวนชิ้นต่อหน้า
    try:
        productperPage = paginator.page(page)
    except (EmptyPage, InvalidPage):
        productperPage = paginator.page(paginator.num_pages)

    #หา id express
    baseProduct = Product.objects.all().values('id', 'name')

    #หา id express
    baseDistributor = Distributor.objects.all().values('id', 'name')

    # button New โอน
    if request.method == 'POST' and 'btnformNewOld' in request.POST:
        # ปุ่มซ่อนไว้สำหรับคนนอกกลุ่ม แต่ต้องเช็คสิทธิที่ server ด้วย ไม่งั้นส่ง POST ตรงๆ ก็โอนรหัสได้
        if not is_edit_new_old(request.user):
            messages.error(request, "คุณไม่มีสิทธิ์ new โอน รหัสสินค้า (ต้องอยู่ในกลุ่ม NewOld)")
            return redirect('home')
        old_product_id = request.POST.get('old_product_id', False)
        new_product_id = request.POST.get('new_product_id', False)
        mess = newOld(old_product_id, new_product_id)
        messages.add_message(request, mess[0], mess[1])
        return redirect('home')
    
    # button Change Exist
    if request.method == 'POST' and 'btnformChangeExist' in request.POST:
        if not is_edit_change_exist(request.user):
            messages.error(request, "คุณไม่มีสิทธิ์ Change Exist รหัสสินค้า (ต้องอยู่ในกลุ่ม ChangeExist)")
            return redirect('home')
        ce_old_product_id = request.POST.get('ce_old_product_id', False)
        ce_new_product_id = request.POST.get('ce_new_product_id', False)
        mess = changeExist(ce_old_product_id, ce_new_product_id)
        messages.add_message(request, mess[0], mess[1])
        return redirect('home')
    
    # button New โอน
    if request.method == 'POST' and 'btnformNewOldDistributor' in request.POST:
        if not is_edit_new_old_distributor(request.user):
            messages.error(request, "คุณไม่มีสิทธิ์ new โอน รหัสผู้จัดจำหน่าย (ต้องอยู่ในกลุ่ม NewOldDistributor)")
            return redirect('home')
        old_distributor_id = request.POST.get('old_distributor_id', False)
        new_distributor_id = request.POST.get('new_distributor_id', False)
        mess = newOldDistributor(old_distributor_id, new_distributor_id)
        messages.add_message(request, mess[0], mess[1])
        return redirect('home')

    #เช็คสิทธิเห็นปุ่ม New โอน หรือ Change Exist
    isEditNewOld = is_edit_new_old(request.user)
    isEditChangeExist = is_edit_change_exist(request.user)
    isEditNewOldDistributor = is_edit_new_old_distributor(request.user)

    '''
    #สร้าง page
    p = Paginator(products, 10)
    page = request.GET.get('page')
    productperPage = p.get_page(page)
    '''


    '''
    first page
    '''

    #หาหน้าต่างการมองเห็นบริษัททั้งหมดของ user
    try:
        company_in = findCompanyIn(request)
    except:
        company_in = BaseBranchCompany.objects.filter(code = active).values('code')

    #ใบขอซื้อ
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)

        permiss = BasePermission.objects.filter(codename ='CAAPR')
        #แบบเก่า
        #permiss_pr = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename='CAAPR').prefetch_related(Prefetch('base_permission', queryset=permiss))
        isPermiss_pr = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename='CAAPR', branch_company__code__in = company_in).values('branch_company__code')
    except:
        isPermiss_pr  = False

    try:
        in_company = BaseBranchCompany.objects.filter(userprofile = user_profile, code__in = isPermiss_pr).exists()
    except:
        pass


    #ถ้าเป็นผู้อนุมัติ
    pr_item_ap = None
    if(isPermiss_pr and in_company):
        try:
            #ดึงข้อมูล PurchaseRequisition
            pr_item_ap = PurchaseRequisition.objects.filter(purchase_status = 2, approver_status = 1, is_draft = False, approver_user = request.user, branch_company__code__in = isPermiss_pr) #หาสถานะรอดำเนินการของผู้อนุมัติ
            #หาความยาวของ index PurchaseRequisition ที่มี สถานะรอดำเนินการของผู้อนุมัติ
        except PurchaseRequisition.DoesNotExist:
            pass

    new_pr = dict()
    if pr_item_ap:
        for obj in pr_item_ap:
            if obj not in new_pr:
                new_pr[obj] = obj

    '''เปลี่ยน flow ผู้มีสิทธิขอซื้อไม่ต้องกดอนุมัติ
    try:
        #ดึงข้อมูล PurchaseRequisition
        pr_item_pc = PurchaseRequisition.objects.filter(purchase_user = request.user.id, purchase_status = 1, branch_company__code__in = isPermiss_pr) #หาสถานะรอดำเนินการของผู้อนุมัติ
    except PurchaseRequisition.DoesNotExist:
        pr_item_pc = None

    if pr_item_pc:
        for obj in pr_item_pc:
            if obj not in new_pr:
                new_pr[obj] = obj    
    '''

    #ใบสั่งซื้อ
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)

        permiss = BasePermission.objects.filter(codename ='CAAPO')
        isPermiss_po = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename='CAAPO', branch_company__code__in = company_in).values('branch_company__code')
    except:
        isPermiss_po  = False

    po_item = None
    #ถ้าเป็นผู้อนุมัติที่มีสิทธิ
    if isPermiss_po:
        try:
            #ดึงข้อมูล PurchaseOrder
            po_item = PurchaseOrder.objects.all().filter(approver_status = 1, amount__isnull = False, amount__gt = 0, is_draft = False, approver_user__isnull = True, cp__isnull = True, branch_company__code__in = isPermiss_po) #หาสถานะรอดำเนินการของผู้อนุมัติ
        except PurchaseOrder.DoesNotExist:
            pass

    new_po = dict()
    if po_item:
        for obj in po_item:
            if obj not in new_po:
                new_po[obj] = obj

    cm_po_item = None
    #เคสที่ดึงมาจากใบเปรียบเทียบมีชื่อคนอนุมัติอยู่แล้ว
    if request.user.is_authenticated:
        try:
            #ดึงข้อมูล PurchaseOrder
            cm_po_item = PurchaseOrder.objects.all().filter(approver_status = 1, amount__isnull = False, amount__gt = 0, is_draft = False, approver_user = request.user, branch_company__code__in = company_in) #หาสถานะรอดำเนินการของผู้อนุมัติ
        except PurchaseOrder.DoesNotExist:
            cm_po_item = None
    
    if cm_po_item:
        for obj in cm_po_item:
            if obj not in new_po:
                new_po[obj] = obj

    ''' อนุมัติใบเปรียบเทียบแบบเก่าเปลี่ยนเป็นแบบ fix ชื่อ
    #ผู้ตรวจสอบ
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)
        permiss = BasePermission.objects.filter(codename__in= ['CAECP1','CAECP2','CAECP3','CAECP4','CAECPD','CAECPA'])
        isPermissAE = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename__in= ['CAECP1','CAECP2','CAECP3','CAECP4','CAECPD','CAECPA']).prefetch_related(Prefetch('base_permission', queryset=permiss)).values('base_permission')
    except:
        isPermissAE = None

    pmAE = []
    if(isPermissAE and in_company):
        for i in isPermissAE:
            obj = BasePermission.objects.get(id = i['base_permission'])
            pmAE.append(obj)

    #ผู้อนุมัติ
    try:
        permiss = BasePermission.objects.filter(codename__in= ['CAACP1','CAACP2','CAACP3','CAACP4','CAACPD','CAACPA'])
        isPermissAA = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename__in= ['CAACP1','CAACP2','CAACP3','CAACP4','CAACPD','CAACPA']).prefetch_related(Prefetch('base_permission', queryset=permiss)).values('base_permission')
    except:
        isPermissAA = None

    pmAA = []
    if(isPermissAA and in_company):
        for i in isPermissAA:
            obj = BasePermission.objects.get(id = i['base_permission'])
            pmAA.append(obj)

    ecm_item = []
    #ถ้าเป็นผู้ตรวจสอบ
    if(isPermissAE and in_company):
        try:
            for ae in pmAE:
                if ae.codename == 'CAECPD':
                    obj = ComparisonPriceDistributor.objects.filter( cp__examiner_status = 1, cp__cm_type = 1, cp__select_bidder_id__isnull = False, cp__branch_company__code__in = company_in).values("cp")
                elif ae.codename == 'CAECPA':
                    obj = ComparisonPriceDistributor.objects.filter( cp__examiner_status = 1, cp__cm_type = 2, cp__select_bidder_id__isnull = False, cp__branch_company__code__in = company_in).values("cp")
                else:
                    obj = ComparisonPriceDistributor.objects.filter( cp__examiner_status = 1, cp__select_bidder_id__isnull = False, is_select = True, amount__range=(ae.ap_amount_min, ae.ap_amount_max), cp__cm_type_id__isnull = True, cp__branch_company__code__in = company_in).values("cp")
                ecm_item.append(obj)
        except ComparisonPriceDistributor.DoesNotExist:
            ecm_item = None

    ecp = []
    new_cm = dict()
    try:
        for item in ecm_item:
            ecp = ComparisonPrice.objects.filter(pk__in = item).distinct()
            if ecp:
                for obj in ecp:
                    if obj not in new_cm:
                        new_cm[obj] = obj
    except:
        pass


    acm_item = []
    #ถ้าเป็นผู้อนุมัติ
    if(isPermissAA and in_company):
        try:
            for aa in pmAA:
                if aa.codename == 'CAACPD':
                    obj = ComparisonPriceDistributor.objects.filter( cp__examiner_status = 2,cp__approver_status = 1, cp__cm_type = 1, cp__select_bidder_id__isnull = False, cp__branch_company__code__in = company_in).values("cp")
                elif aa.codename == 'CAACPA':
                    obj = ComparisonPriceDistributor.objects.filter( cp__examiner_status = 2,cp__approver_status = 1, cp__cm_type = 2, cp__select_bidder_id__isnull = False, cp__branch_company__code__in = company_in).values("cp")
                else:
                    obj = ComparisonPriceDistributor.objects.filter( cp__examiner_status = 2,cp__approver_status = 1, cp__select_bidder_id__isnull = False, is_select = True, amount__range=(aa.ap_amount_min, aa.ap_amount_max), cp__cm_type_id__isnull = True, cp__branch_company__code__in = company_in).values("cp")
                acm_item.append(obj)
        except ComparisonPriceDistributor.DoesNotExist:
            acm_item = None

    acp = []
    try:
        for item in acm_item:
            acp = ComparisonPrice.objects.filter(pk__in = item).distinct()
            if acp:
                for obj in acp:
                    if obj not in new_cm:
                        new_cm[obj] = obj
    except:
        pass

    '''

    #ถ้าเป็นผู้ตรวจสอบ ใบเปรียบเทียบ
    ecm_item = []
    try:
        ecm_item = ComparisonPrice.objects.filter(examiner_status = 1, is_draft = False, is_cancel = False, examiner_user = request.user, branch_company__code__in = company_in)
    except ComparisonPrice.DoesNotExist:
        ecm_item = None

    new_cm = dict()

    try:
        for obj in ecm_item:
            if obj not in new_cm:
                new_cm[obj] = obj
    except:
        pass


    #ถ้าเป็นผู้อนุมัติ ใบเปรียบเทียบ
    acm_item = []
    try:
        acm_item = ComparisonPrice.objects.filter(examiner_status = 2, is_draft = False, is_cancel = False, approver_status = 1, approver_user = request.user, branch_company__code__in = company_in)
    except ComparisonPrice.DoesNotExist:
        acm_item = None
        
    try:
        for obj in acm_item:
            if obj not in new_cm:
                new_cm[obj] = obj
    except:
        pass

    #ถ้าเป็นผู้อนุมัติพิเศษ ใบเปรียบเทียบ
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)

        permiss = BasePermission.objects.filter(codename ='CASCP')
        isPermiss_scp = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename='CASCP', branch_company__code__in = company_in).values('branch_company__code', 'base_permission')
    except:
        isPermiss_scp  = None

    pmAA = []
    if(isPermiss_scp):
        for i in isPermiss_scp:
            obj = BasePermission.objects.get(id = i['base_permission'])
            pmAA.append(obj)

    cpd_item = []
    #ถ้าเป็นผู้อนุมัติที่มีสิทธิ
    if isPermiss_scp:
        for aa in isPermiss_scp:
            for pm in pmAA:
                try:
                    #ดึงข้อมูล PurchaseOrder
                    obj = ComparisonPriceDistributor.objects.filter( cp__examiner_status = 2,cp__approver_status = 2, cp__special_approver_status = 1, cp__is_draft = False, cp__is_cancel = False, is_select = True, amount__range=(pm.ap_amount_min, pm.ap_amount_max), cp__cm_type_id__isnull = True, cp__branch_company__code = aa['branch_company__code']).values("cp")
                    cpd_item.append(obj)
                except ComparisonPriceDistributor.DoesNotExist:
                    pass
    
    scp = []
    try:
        for item in cpd_item:
            scp = ComparisonPrice.objects.filter(pk__in = item).distinct()
            if scp:
                for obj in scp:
                    if obj not in new_cm:
                        new_cm[obj] = obj
    except:
        pass

    '''
    scm_item = []
    try:
        scm_item = ComparisonPrice.objects.filter(examiner_status = 2, approver_status = 2, special_approver_status = 1, branch_company__code__in = company_in)
    except ComparisonPrice.DoesNotExist:
        scm_item = None
        
    try:
        for obj in scm_item:
            if obj not in new_cm:
                new_cm[obj] = obj
    except:
        pass
    
    '''
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)
        visible_tab = BaseVisible.objects.filter(userprofile = user_profile)
    except:
        visible_tab = None
    
    isStaff = False
    isMobile = False
    isPermission = False

    ###################### Mobile Menu ##################
    #มีสิทธิอนุมัติ pr, cp หรือ po
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)
        isPermission = PositionBasePermission.objects.filter(position_id = user_profile.position_id, branch_company__code__in = company_in).exists()
    except UserProfile.DoesNotExist or PositionBasePermission.DoesNotExist:
        pass

    for tab in visible_tab:
        if 'Category' in tab.name:
            isStaff = True
            break
        if 'Mobile' in tab.name:
            isMobile = True
            break

    #สังกัดบริษัทของคนนั้นๆ
    user_in_comp = None
    try:
        ucd = UserCarDepartment.objects.get(user = request.user.id)
        company = BaseBranchCompany.objects.get(code = ucd.in_comp.code)
        user_in_comp = company.code
    except:
        pass

    isApproveMA = False
    try:
        isApproveMA = ApproveCarDepartment.objects.filter(user = request.user.id).exists()
    except ApproveCarDepartment.DoesNotExist:
        pass

    isMobileMenu = False
    if isMobile and not isPermission and not isStaff:
        isMobileMenu = True

    if isStaff:
        return render(request,'index.html', {'products':productperPage , 'category':categories_page, 'baseProduct':baseProduct, 'isEditNewOld': isEditNewOld, 'isEditChangeExist': isEditChangeExist,'isEditNewOldDistributor': isEditNewOldDistributor, active :"active show", 'baseDistributor': baseDistributor, "colorNav":"enableNav"})
    elif isPermission:
        return render(request,'firstPage.html', {'prs':new_pr,'pos':new_po,'cms':new_cm, active :"active show", "colorNav":"enableNav", "isMobile": isMobile})
    elif isMobileMenu:
        return render(request, "mobileApp/menu.html", {"disableTab":"disableTab","colorNav":"disableNav", "user_in_comp": user_in_comp, "isApproveMA": isApproveMA, "isMobileMenu": isMobileMenu})
    else:
        #ผู้ใช้ที่ยังไม่ได้กำหนดสิทธิ ให้แสดงหน้าแรกแบบว่าง แทนการ return None
        return render(request,'firstPage.html', {'prs':new_pr,'pos':new_po,'cms':new_cm, active :"active show", "colorNav":"enableNav", "isMobile": isMobile})


def productPage(request, category_slug, product_slug):
    try:
        product = Product.objects.get(category__slug = category_slug, slug = product_slug)
    except Exception as e:
        raise e
    return render(request,'product.html', {'product':product})

def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart


@login_required(login_url='signIn') #ถ้า addCart แล้วยังไม่ได้ login ก็ให้ไปหน้า signIn
def addCart(request, product_id):
    #ส่งรหัสสินค้ามา
    #ดึงสินค้าตามรหัสที่ส่งมา
    product = Product.objects.get(id=product_id) #หา Product จาก id ที่ส่งมา
    #สร้างตะกร้าสินค้า
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request)) #หาตะกร้าสินค้า
    except Cart.DoesNotExist:
        cart = Cart.objects.create(cart_id=_cart_id(request)) #ถ้าไม่มีตะกร้าสินค้าให้สร้างใหม่
        cart.save()

    #ซื้อสินค้าอันนี้คือกดเพิ่มสินค้า
    try:
        #ซื้อรายการสินค้าซ้ำ
        cart_item = CartItem.objects.get(product=product,cart=cart) #หาว่ามี cart_item หรือยัง
        if cart_item.quantity < cart_item.product.stock :
            #เพิ่มจำนวนสินค้า
            cart_item.quantity += 1
            #บันทึกลงฐานข้อมูล
            cart_item.save()
    except CartItem.DoesNotExist :
        #หา CartItem คือสั่งรายการครั้งแรก
        #สร้าง CartItem และ บันทึกลงฐานข้อมูล
        cart_item = CartItem.objects.create(
            product = product,
            cart = cart,
            quantity = 1,
        )
        cart_item.save()
    return redirect('cartdetail')


def cartdetail(request):
    total = 0 #ผลรวมสินค้าทั้งหมดในตะกร้า
    counter = 0 #จำนวนสินค้าทั้งหมด
    cart_items = None 

    try:
        cart = Cart.objects.get(cart_id = _cart_id(request)) #ดึงตะกร้า
        cart_items = CartItem.objects.filter(cart = cart, active = True) #ดึงข้อมูลสินค้าในตะกร้า
        for item in cart_items:
            total+=(item.product.price*item.quantity) #ผลรวมของสินค้าทุกชิ้น
            counter+=item.quantity #ผลรวมของจำนวนสินค้าทุกชิ้น
    except Exception as e:
        pass #ไม่ต้องทำไร

    stripe.api_key = settings.SECRET_KEY
    strip_total = int(total*100) #เช่น 800 strip มองเป็น 8 เลยต้อง  *100
    description = "Payment Online"
    data_key = settings.PUBLIC_KEY

    if request.method == "POST":
        try:
            #ชื่อจากใน POST เอามาจากปริ้นคำสั่ง print(request.POST) แล้ว link ฟิลด์กับ order ที่หน้า admin
            token = request.POST['stripeToken']
            email = request.POST['stripeEmail']
            name = request.POST['stripeBillingName']
            address = request.POST['stripeBillingAddressLine1']
            city = request.POST['stripeBillingAddressCity']
            postcode = request.POST['stripeShippingAddressZip']

            # print(request.POST)

            customer = stripe.Customer.create(
                email = email,
                source = token,
            )

            charge = stripe.Charge.create(
                amount = strip_total,
                currency = "thb",
                description = description,
                customer = customer.id
            )

            #บันทึกข้อมูลใบสั่งซื้อ (ดึงข้อมูลจาก request.POST ไป save ใน db order)
            order = Order.objects.create(
                name = name,
                address = address,
                city = city,
                postcode = postcode,
                total = total,
                email = email,
                token = token,
            )
            order.save()

            #บันทึกรายการสั่งซื้อ
            #ใน cart_items มีสินค้าเช่น รองเท้า, กระเป๋า เลยต้องวนลูปทุกตัว
            for item in cart_items:
                order_item = OrderItem.objects.create(
                    product = item.product.name,
                    quantity = item.quantity,
                    price = item.product.price,
                    order = order,
                )
                order_item.save()

                #ลดจำนวน stock หลังจากที่จ่ายเงินแล้ว
                product = Product.objects.get(id = item.product.id) #หา product จาก product id
                product.stock = int(item.product.stock - item.quantity) #จำนวนสินค้าในสต็อก = ในสต็อก - ที่ซื้อ
                product.save() #บันทึก

                item.delete() #ล้างตะกร้าสินค้า
            return redirect('thankyou')

        except stripe.error.CardError as e:
            return False, e

    return render(request,'cartdetail.html',
    dict(cart_items=cart_items, total = total, counter = counter,
    data_key = data_key, strip_total = strip_total, description = description))

def removeCart(request, product_id):
    #หา cart ที่เลือกอยู๋ A
    cart = Cart.objects.get(cart_id = _cart_id(request))
    #หาสินค้าที่เลือกจะลบ 2
    product = get_object_or_404(Product,id = product_id)

    #ลบรายการที่มี product และ cart ตรงกับที่เลือกอยู๋
    cartItem = CartItem.objects.get(product = product, cart = cart)
    #ลบรายการสินค้า 2 ที่อยู่ในตะกร้า A
    cartItem.delete()
    return redirect('cartdetail')

def signUpView(request):
    #ถ้าส่งข้อมูลจาก form signup มา
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        profile_form = UserProfileForm(request.POST)
        if form.is_valid() and profile_form.is_valid():
            #บันทึกข้อมูล User
            user = form.save()

            profile = profile_form.save(commit=False)
            profile.user = user

            profile.save()
            #บันทึก Group Customer
            #ดึง username จากฟอร์มมาใช้
            username = form.cleaned_data.get('username')
            #ดึง user จาก db มาใช้
            signUpUser = User.objects.get(username = username)
            #จัด Group
            #customer_group = Group.objects.get(name = "Customer")
            #customer_group.user_set.add(signUpUser)
            return redirect('signIn')

    else:
        form = SignUpForm()
        profile_form = UserProfileForm()
    context = {'form':form, 'profile_form':profile_form}
    return render(request, "signup.html", context)

@never_cache
def signInView(request):
    # login อยู่แล้วไม่ต้องเห็นฟอร์ม login อีก (กัน Safari/ปุ่ม Back เอาหน้า login เก่าที่ถือ CSRF token ก่อน login มาส่งซ้ำ)
    if request.user.is_authenticated and 'company_code' in request.session:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(data = request.POST)
        if form.is_valid():
            username = request.POST['username']
            password = request.POST['password']
            user = authenticate(username=username,password=password)
            #ถ้าล็อกอินสำเร็จไปหน้า home else ให้ไปสมัครใหม่
            if user is not None:
                login(request, user)
                try:
                    user_profile = UserProfile.objects.get(user = request.user.id)
                    company = BaseBranchCompany.objects.filter(userprofile = user_profile).first()
                except:
                    company = None
                if company is not None:
                    request.session['company_code'] = company.code
                    request.session['company'] = company.name
                return redirect('home')
            else:
                return redirect('signUp')
    else:
        form = AuthenticationForm()
        company = BaseBranchCompany.objects.first()
        #ฐานข้อมูลยังไม่มีบริษัท (เช่น DB ใหม่) ไม่ต้องตั้ง session ไม่งั้นหน้า login error
        if company is not None:
            request.session['company_code'] = company.code
            request.session['company'] = company.name

    return render(request, 'signin.html', {'form':form,})

def signOutView(request):
    logout(request)
    return redirect('signIn')

def search(request):
    active = request.session.get('company_code', 'ALL')

    name = request.GET['title']
    products = Product.objects.filter(Q(name__icontains=name) | Q(id__icontains=name))
    return render(request,'index.html', {'products':products,active :"active show","colorNav":"enableNav"})

def orderHistory(request):
    #ดึง order ทั้งหมดของ user คนนี้
    if request.user.is_authenticated:
        email = str(request.user.email) #หา order จาก email เพราะ  email ไม่มีทางซ้ำกันอยู่แล้ว
        orders = Order.objects.filter(email=email)#ดึง order ทั้งหมด
    return render(request, 'orders.html', {'orders':orders})

def viewOrder(request, order_id):
    #ดึง order ที่เลือกของ user คนนี้
    if request.user.is_authenticated:
        email = str(request.user.email) #หา order จาก email เพราะ  email ไม่มีทางซ้ำกันอยู่แล้ว
        order = Order.objects.get(email=email, id=order_id) #ดึง order ที่เลือก
        order_items = OrderItem.objects.filter(order= order) #หา OrderItem
    return render(request, 'viewOrder.html', {'order':order, 'order_items': order_items})

def thankyou(request):
    return render(request, 'thankyou.html')

def requisitionPageMode(mode):
    if mode == 1:
        return 'requisitions_page'
    elif mode == 2:
        return 'ap_pr_page'
    elif mode == 4:
        return 'h_requisitions_page'
    elif mode == 5:
        return 'h_i_pr_page'

def requisitionShowMode(mode):
    if mode == 1:
        return 'requisitions_show'
    elif mode == 2:
        return 'ap_pr_show'
    elif mode == 4:
        return 'h_requisitions_show'
    elif mode == 5:
        return 'h_i_pr_show'

def PRPageMode(mode):
    if mode == 1:
        return 'pr_page'
    elif mode == 2:
        return 'ap_pr_page'
    elif mode == 3:
        return 'rc_page'
    elif mode == 4:
        return 'h_pr_page'
    elif mode == 5:
        return 'h_i_pr_page'

def PRShowMode(mode):
    if mode == 1:
        return 'pr_show'
    elif mode == 2:
        return 'ap_pr_show'
    elif mode == 3:
        return 'rc_show'
    elif mode == 4:
        return 'h_pr_show'
    elif mode == 5:
        return 'h_i_pr_show'

def CPPageMode(mode):
    if mode == 1:
        return 'cp_page'
    elif mode == 2:
        return 'ap_cp_page'
    elif mode == 3:
        return 'rc_page'
    elif mode == 4:
        return 'h_cp_page'
    elif mode == 5:
        return 'h_i_cp_page'

def CPShowMode(mode):
    if mode == 1:
        return 'cp_show'
    elif mode == 2:
        return 'ap_cp_show'
    elif mode == 3:
        return 'rc_show'
    elif mode == 4:
        return 'h_cp_show'
    elif mode == 5:
        return 'h_i_cp_show'

def POPageMode(mode):
    if mode == 1:
        return 'po_page'
    elif mode == 2:
        return 'ap_po_page'
    elif mode == 3:
        return 'rc_page'
    elif mode == 4:
        return 'h_po_page'
    elif mode == 5:
        return 'h_i_po_page'

def POShowMode(mode):
    if mode == 1:
        return 'po_show'
    elif mode == 2:
        return 'ap_po_show'
    elif mode == 3:
        return 'rc_show'
    elif mode == 4:
        return 'h_po_show'
    elif mode == 5:
        return 'h_i_po_show'

def IVPageMode(mode):
    if mode == 1:
        return 'iv_page'
    elif mode == 4:
        return 'h_ex_iv_page'

def IVShowMode(mode):
    if mode == 1:
        return 'iv_show'
    elif mode == 4:
        return 'h_ex_iv_show'
    
def MAPageMode(mode):
    if mode == 1:
        return 'ma_page'
    elif mode == 4:
        return 'h_ma_page'

def MAShowMode(mode):
    if mode == 1:
        return 'ma_show'
    elif mode == 4:
        return 'h_ma_show'

@login_required(login_url='signIn')
@permission_required('auth.view_user', login_url='requisition')
def requisitionAll(request):
    data = Requisition.objects.all()
    myFilter = RequisitionFilter(request.GET, queryset = data)
    data = myFilter.qs
    return render(request,'requisitionAll.html',{'requisitions':data, 'filter':myFilter})

def requisitionItemAll(request, requisition_id):
    #ดึงใบเบิกของ
    data = Requisition.objects.get(id = requisition_id)
    #ดึงสินค้าในใบเบิกของ
    items = RequisitionItem.objects.filter(requisition_id=requisition_id)

    # form สินค้าในใบเบิกของ
    form = RequisitionItemForm(request.POST or None, initial={'requisition_id': requisition_id})
    if form.is_valid():
        form.save()
        return redirect('createRequisitionItem', requisition_id = requisition_id)

def findStatusApprove(request, id, status):
    try:
        user = User.objects.get(id = id)
        if(status != 'รออนุมัติ'):
            approve_name = user.first_name + " " + user.last_name
        else:
            approve_name = ""
    except:
        approve_name = ""
    return approve_name

#ใช้ได้เหมือนกันกับ  CrudView 
def crudRequisitionItemView(request, requisition_id):
    users = RequisitionItem.objects.filter(requisition_id = requisition_id)
    requisition = Requisition.objects.get(id = requisition_id)

    user_login = User.objects.get(id = request.user.id)

    #หาชื่อหัวหน้างาน
    chief_approve_name = findStatusApprove(request, requisition.chief_approve_user_id, requisition.chief_approve_status)
    #หาชื่อเจ้าหน้าที่พัสดุ
    supplies_approve_name = findStatusApprove(request, requisition.supplies_approve_user_id, requisition.supplies_approve_status)
    
    context = {
        'users': users,
        'requisition': requisition,
        'chief_approve_name': chief_approve_name,
        'supplies_approve_name': supplies_approve_name,
    }
    if request.method == 'POST':
        status = request.POST['status'] or None
        obj = Requisition.objects.get(id = requisition_id)
        if(user_login.has_perm('auth.change_user')):
            obj.chief_approve_status = status
            obj.chief_approve_user_id = request.user.id
        if(user_login.has_perm('auth.add_user')):
            obj.supplies_approve_status = status
            obj.supplies_approve_user_id = request.user.id
        obj.save()
        return redirect('crudRequisitionItemView', requisition_id = requisition_id)
    
    return render(request, "requisitionItemDetail.html", context)
    
@login_required(login_url='signIn')
def requisition(request):
    active = request.session.get('company_code', 'ALL')

    month = datetime.datetime.now().month
    year = datetime.datetime.now().year
    '''
    data = Requisition.objects.filter(Q(created__year__gte = year,
                              created__month__gte= month,
                              created__year__lte = year,
                              created__month__lte = month) | Q(purchase_requisition_id__isnull = True))   
    '''
    data = Requisition.objects.filter(Q(invoice_id__isnull = True) & Q(purchase_requisition_id__isnull = True) & Q(is_edit = True), branch_company__code = active)

    #กรองข้อมูล
    myFilter = RequisitionFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    #?focus=<id> หลังบันทึก: เปิดหน้าที่มีใบนั้นอยู่ แล้วเลื่อนไปที่แถว
    p = Paginator(data, 10)
    page, focus_id = focus_page(request, data, p)
    dataPage = p.get_page(page)

    context = {
            'requisitions':dataPage,
            'focus_id':focus_id,
            'filter':myFilter,
            'requisitions_page': "tab-active",
            'requisitions_show': "show",
            active :"active show",
            "colorNav":"enableNav"
    }

    return render(request,'requisition/viewRequisition.html', context)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def createRequisition(request):
    active = request.session.get('company_code', 'ALL')
    company = BaseBranchCompany.objects.get(code = active)
    #requestName = User.objects.all()
    #chiefName = User.objects.filter(groups__name='หัวหน้างาน')
    
    try:
        form = RequisitionForm(request, request.POST or None, initial={'branch_company': company})
        if form.is_valid():
                form = RequisitionForm(request, request.POST or None, request.FILES)
                new_contact = form.save(commit=False)
                new_contact.supplies_approve_user_name_id = request.user.id

                try:
                    userProfile = UserProfile.objects.get(user = new_contact.name)
                    new_contact.section = userProfile.department
                except UserProfile.DoesNotExist:
                    pass
                new_contact.save()

                #อัพเดทประเภทการซ่อม ในใบแจ้งซ่อม
                try:
                    mas = Maintenance.objects.filter(id = new_contact.ma_id)
                    for i in mas:
                        i.repair_type = new_contact.repair_type
                        i.save()
                except Maintenance.DoesNotExist:
                    pass
                
                # บันทึก ManyToMany relationships
                form.save_m2m()
                #รวมหน้าสร้างใบขอเบิกกับหน้าเพิ่มรายการ: ไปหน้า editAll แล้วเปิดหน้าต่างเพิ่มสินค้าให้อัตโนมัติ (?new=1)
                return HttpResponseRedirect(reverse('editAllRequisition', args=(new_contact.pk,)) + '?new=1')
    except ValueError:
        pass

    #ใช้หน้าตาเดียวกับ requisitionItem/editAll (create_mode = ยังไม่มีใบขอเบิก ยังเพิ่มรายการไม่ได้)
    #ที่อยู่บริษัทในหัวเอกสาร หาแบบเดียวกับ Requisition.save()
    company_address = BranchCompanyBaseAdress.objects.filter(branch_company__code = company.code).first()
    context = {
        'form':form,
        'create_mode': True,
        'requisition': Requisition(branch_company=company, address_company=company_address.address if company_address else None),
        'users': [],
        'baseUrgency': BaseUrgency.objects.all(),
        'baseUnit': BaseUnit.objects.all(),
        'bc': company,
        #'requestName':requestName,
        #'chiefName':chiefName,
        'requisitions_page': "tab-active",
        'requisitions_show': "show",
        active :"active show",
        "disableTab":"disableTab",
        "colorNav":"disableNav"
    }
    return render(request, "requisition/editAllRequisition.html", context)

def removeRequisition(request, id):
    requisition = Requisition.objects.get(id = id)
    #ลบ item ใน Requisition ด้วย
    items = RequisitionItem.objects.filter(requisition_id = id)
    items.delete()
    #ลบ Requisition ทีหลัง
    requisition.delete()
    return redirect('requisition')

def editRequisition(request, id):
    requisition = Requisition.objects.get(id=id)
    form = RequisitionForm(request, instance=requisition)

    if request.method == 'POST':
        form = RequisitionForm(request, request.POST, request.FILES, instance=requisition)
        if form.is_valid():
            new_contact = form.save()
            try :
                obj = PurchaseRequisition.objects.get(requisition = new_contact.pk)
                obj.purchase_user_id = requisition.chief_approve_user_name
                obj.save()
            except PurchaseRequisition.DoesNotExist :
                pass
            #กลับหน้ารายการ แล้วเลื่อนไปที่แถวของใบนี้
            return redirect_list_focus('requisition', new_contact, request)

    context = {
        'form':form,
        'requisitions_page': "tab-active",
        'requisitions_show': "show",
    }
    return render(request, "requisition/createRequisition.html", context)

def createRequisitionItem(request, requisition_id):
    template_name = 'requisitionItem/createRequisitionItem.html'
    heading_message = 'Model Formset Demo'

    active = request.session.get('company_code', 'ALL')
    bc = BaseBranchCompany.objects.get(code = active)

    requisition = Requisition.objects.get(id=requisition_id)

    formset = RequisitionItemModelFormset(request.POST or None, queryset=RequisitionItem.objects.none())
    if request.method == 'POST':
        formset = RequisitionItemModelFormset(request.POST or None)
        if formset.is_valid():
            # save po item
            for form in formset:
                # only save if name is present
                if form.cleaned_data.get('product_name'):
                    obj = form.save(commit=False)
                    obj.requisition_id = requisition.id
                    obj.requisit = requisition
                    obj.quantity_pr = int(obj.quantity) - int(obj.quantity_take)
                    obj.save()
            #redirect นอก loop
            return redirect('viewPO')

    context = {
        'requisition':requisition,
        'po_page': "tab-active",
        'po_show': "show",
        'bc': bc,
        'formset': formset,
        'heading': heading_message,
    }
    return render(request, template_name, context)

def removeRequisitionItem(request, item_id):
    item = RequisitionItem.objects.get(id = item_id)
    requisition = Requisition.objects.get(id = item.requisition_id)
    item.delete()
    return redirect('createRequisitionItem', requisition_id = requisition.id)

def editRequisitionItem(request, item_id):
    item = get_object_or_404(RequisitionItem, id = item_id)
    requisit = Requisition.objects.get(id = item.requisition_id)
    item_all = RequisitionItem.objects.filter(requisition_id = item.requisition_id)
    form = RequisitionItemForm(instance=item )

    if request.method == 'POST':
        form = RequisitionItemForm(request.POST, instance=item )
        return redirect('createRequisitionItem', requisition_id = requisit.id)
    else:
        form = RequisitionItemForm(instance=item)
        return redirect('createRequisitionItem', requisition_id = requisit.id)

def createInvoiceAndItem(rqs, obj):
    #ถ้ามี invoice_code และเป็นหน่วยงานภายใน (agency.id = 1) ให้สร้าง invoice
    if rqs.branch_company.invoice_code and float(obj.quantity_take) > 0 and rqs.agency.id == 1:

        have_iv_id = Invoice.objects.filter(requisit = rqs).first()
        if not have_iv_id:
            # ไม่ Invoice create invoice
            iv = Invoice.objects.create(
                bring_name = rqs.name,
                payer_name = rqs.supplies_approve_user_name,
                car = rqs.car,
                note = rqs.note,
                expense_dept = rqs.expense_dept,
                branch_company = rqs.branch_company,
                requisit = rqs
            )
            iv.save()
            # set have_iv_id
            have_iv_id = iv

        #create invoice item
        iv_item = InvoiceItem.objects.create(
            iv = have_iv_id,
            item = obj,
            quantity = obj.quantity_take,
            unit = obj.unit
        )
        iv_item.save()

def updateInvoice(rqs):
    #update invoid
    try:
        iv = Invoice.objects.get(requisit = rqs)
        iv.bring_name = rqs.name
        iv.payer_name = rqs.supplies_approve_user_name
        iv.car = rqs.car
        iv.note = rqs.note
        iv.expense_dept = rqs.expense_dept
        iv.save()
    except Invoice.DoesNotExist:
        pass

def updateInvoiceAndItem(rqs, obj):
    #update invoid
    updateInvoice(rqs)

    iv = Invoice.objects.get(requisit = rqs)
    #update invoid item
    if float(obj.quantity_take) > 0:
        try:
            #มีแล้ว update
            iv_item = InvoiceItem.objects.get(item = obj)
            iv_item.quantity = obj.quantity_take
            iv_item.unit = obj.unit
            iv_item.save()
        except InvoiceItem.DoesNotExist:
            #ยังไม่มีให้ create
            iv_item = InvoiceItem.objects.create(
                iv = iv,
                item = obj,
                quantity = obj.quantity_take,
                unit = obj.unit
            )
            iv_item.save()
    else:
        #obj.quantity_take = 0 ลบ item
        try:
          item =  InvoiceItem.objects.get(item = obj)
          item.delete()
        except InvoiceItem.DoesNotExist:
            pass

def CUInvoiceAndItem(request, rq_id):
    iv = None
    rqs = Requisition.objects.get(id = rq_id)
    have_iv_id = Invoice.objects.filter(requisit = rq_id).first()

    have_item = RequisitionItem.objects.filter(requisit = rqs).exists()#มีสินค้าในใบขอเบิกไหม
    have_take_item = RequisitionItem.objects.filter(requisit = rqs, quantity_take__gt = 0).exists()#มีจำนวนที่จ่าย
    have_pr_item = RequisitionItem.objects.filter(requisit = rqs, quantity_pr__gt = 0).exists()#มีจำนวนที่ซื้อ

    #ถ้ามีจำนวนที่ต้องจ่าย และ invoice_code และเป็นหน่วยงานภายใน (agency.id = 1) ให้สร้าง invoice
    if have_take_item and rqs.branch_company.invoice_code and rqs.agency.id == 1:
        if have_iv_id:
            updateInvoice(rqs)
        else:
            #สร้าง invioce
            iv = Invoice.objects.create(
                bring_name = rqs.name,
                payer_name = rqs.supplies_approve_user_name,
                car = rqs.car,
                note = rqs.note,
                expense_dept = rqs.expense_dept,
                branch_company = rqs.branch_company,
                requisit = rqs
            )
            iv.save()

            #สร้าง invioce item
            r_items = RequisitionItem.objects.filter(requisit = rqs, quantity_take__gt = 0)
            for r_i in r_items:
                iv_item = InvoiceItem.objects.create(
                    iv = iv,
                    item = r_i,
                    quantity = r_i.quantity_take,
                    unit = r_i.unit
                )
                iv_item.save()

            #เก็บ invoice id ใน requisition
            rqs.invoice_id = iv.pk
            rqs.iv_ref_no = iv.ref_no

            if not have_pr_item:#ถ้าไม่มีจำนวนที่ต้องซื้อ ปิดใบเบิกเลย
                rqs.is_edit = False

            rqs.save()

    elif have_item and rqs.branch_company.invoice_code and rqs.agency.id == 2:#กรณีหน่วยงานภายนอก ไม่มีการออกใบจ่าย
        #ถ้าเป็นหน่วยงานภายนอกให้ลบ iv
        if have_iv_id:
          #ลบ iv item ก่อน
          items =  InvoiceItem.objects.filter(iv = have_iv_id)
          items.delete()

          #set invoice_id ใน requisition เป็น None
          rqs.invoice_id = None
          rqs.iv_ref_no = None

          #ลบ iv หลังจากนั้น
          have_iv_id.delete()
        
        if not have_pr_item:
            rqs.is_edit = False #ปิดใบเบิกเลย กรณีหน่วยงานภายนอกและไม่มีจำนวนที่ซื้อ
        rqs.save()

    if not have_item:#ถ้าไม่มีสินค้าในใบขอเบิก
        messages.error(request, "ไม่สามารถสร้างใบขอซื้อหรือใบจ่ายสินค้าภายในได้ เนื่องจากไม่มีสินค้าในใบขอเบิก")
        return redirect('preparePR')
    if have_pr_item: #มีจำนวนที่ต้องซื้อ เข้า createPR
        return HttpResponseRedirect(reverse('createPR', args=(rq_id,)))
    elif iv: #มีการจ่ายภายใน
        messages.success(request, "สร้างใบจ่ายสินค้าภายใน " + str(iv.ref_no)+ " เรียบร้อยแล้ว")
        return redirect('preparePR')
    else: #กรณีหน่วยงานภายนอก ไม่มีการออกใบขอซื้อหรือใบจ่าย
        messages.warning(request, "ใบขอเบิกนี้เป็นหน่วยงานภายนอกและไม่มีการออกใบขอซื้อ ข้อมูลเป็นประวัติใบขอเบิกเรียบร้อยแล้ว")
        return redirect('preparePR')
# class CrudView(PermissionRequiredMixin, TemplateView):
#    raise_exception = True 
#    permission_required = 'stock.cruduser.change_cruduser'

class CrudView(TemplateView):
    template_name = 'requisition/crud.html'
    def get_context_data(self, *args, **kwargs):
        active = self.request.session.get('company_code', 'ALL')

        bc = BaseBranchCompany.objects.get(code = active)
        context = super().get_context_data(*args,**kwargs)
        users = RequisitionItem.objects.filter(requisition_id = self.kwargs['requisition_id'])
        context['users'] = users
        requisition = Requisition.objects.get(id=self.kwargs['requisition_id'])
        context['requisition'] = requisition
        try:
            pr = PurchaseRequisition.objects.get(id = requisition.purchase_requisition_id)
        except:
            pr = ""

        #หากมีการเบิกสินค้านี้ ของทะเบียนรถหรือเครื่องจักรเดียวกัน ภายใน 30, 90, 365 
        distinct_products = {
            product : created 
            for product, created in RequisitionItem.objects.filter(
                ~Q(requisition_id = self.kwargs['requisition_id']),
                Q(requisit__rq_type__id=1) | Q(requisit__rq_type__id=2),
                requisit__created__lt=requisition.created,
                requisit__car=requisition.car,
                requisit__branch_company = requisition.branch_company
            ).values_list('product', 'requisit__created')
        }

        #set alert_level text ภายใน 30, 90, 365
        for item in users:
            created = distinct_products.get(item.product_id) if item.product_id else None #รายการที่ไม่ได้ผูกสินค้า (product = None) ไม่ต้องเช็ค
            if created:
                diff_days = (item.requisit.created - created).days
                if diff_days <= 30:
                    item.alert_level = "***"
                elif diff_days <= 90:
                    item.alert_level = "**"
                elif diff_days <= 365:
                    item.alert_level = "*"
                else:
                    item.alert_level = ""
            
        context['pr'] = pr
        context['baseUrgency'] = BaseUrgency.objects.all()
        context['baseUnit'] = BaseUnit.objects.all()
        context['baseProduct'] = Product.objects.all().values('id', 'name')
        context['requisitions_page'] = "tab-active"
        context['requisitions_show'] = "show"
        context['bc'] = bc
        context[active] = "active show"
        context['disableTab'] = "disableTab"
        context['colorNav'] = "disableNav"

        return context

class CreateCrudUser(View):

    def  get(self, request, *args, **kwargs):
        name1 = request.GET.get('name', None)
        description1 = request.GET.get('description', None)
        quantity1 = request.GET.get('quantity', None)
        quantityTake1 = request.GET.get('quantity_take', None)
        machine1 = request.GET.get('machine', None)
        desireddate1 = request.GET.get('desired_date', None) or None
        unit1 = request.GET.get('unit', None)
        urgency1 = request.GET.get('urgency', None)
        product1 = request.GET.get('product', None)
        
        try:
            product_item = get_object_or_404(Product, id=product1)
        except:
            product_item = None

        try:
            if(not quantityTake1):
                quantityTake1 = 0
            quantityPQ  = float(quantity1) - float(quantityTake1)
        except:
            quantityPQ = 0

        rqs = Requisition.objects.get(id=kwargs['requisition_id'])

        if not description1:
            description1 = rqs.repair_type.name
        if not machine1:
            machine1 = rqs.car.name + rqs.car.code #ใช้ในระบบงาน version ใหม่ดึงจาก car.name + car.code อันเก่าดึงจาก machine 10/10/2024
        if not desireddate1:
            desireddate1 = rqs.desired_date
        if not urgency1:
            urgency1 = rqs.urgency.id

        #08-07-2024 repair_type -> description, machine -> car
        obj = RequisitionItem.objects.create(
            requisition_id = kwargs['requisition_id'],
            product_name = name1,
            unit = unit1,
            quantity = quantity1,
            quantity_take = quantityTake1,
            quantity_pr = quantityPQ,
            requisit = rqs,
            product = product_item,
            description = description1,
            machine = machine1,
            desired_date = desireddate1,
            urgency = urgency1,
        )

        ''' 24/10/2024 เปลี่ยน flow ออกใบจ่ายสินค้า จากการกดสร้างใบขอซื้อและใบจ่ายสินค้าภายในแทน
        ############# create invoice ##############
        createInvoiceAndItem(rqs, obj)
        '''

        user = {'id':obj.id,'name':obj.product_name,'description':obj.description,
        'quantity':obj.quantity,'quantity_take':obj.quantity_take,'machine':obj.machine,'desired_date':obj.desired_date,
        'unit':obj.unit, 'urgency': obj.urgency}

        data = {
            'user': user
        }
        return JsonResponse(data)

class UpdateCrudUser(View):

    def  get(self, request, *args, **kwargs):
        id1 = request.GET.get('id', None)
        name1 = request.GET.get('name', None)
        description1 = request.GET.get('description', None)
        quantity1 = request.GET.get('quantity', None)
        quantityTake1 = request.GET.get('quantity_take', None)
        machine1 = request.GET.get('machine', None)
        desireddate1 = request.GET.get('desired_date', None)
        unit1 = request.GET.get('unit', None)
        urgency1 = request.GET.get('urgency', None)
        product1 = request.GET.get('product', None)

        try:
            product_item = get_object_or_404(Product, id=product1)
        except:
            product_item = None

        try:
            quantityPQ  = float(quantity1) - float(quantityTake1)
        except:
            quantityPQ = 0

        rqs = Requisition.objects.get(id=kwargs['requisition_id'])

        #08-07-2024 repair_type -> description, machine -> car
        obj = RequisitionItem.objects.get(id=id1)
        obj.requisition_id = kwargs['requisition_id']
        obj.product_name = name1
        obj.quantity = quantity1
        obj.quantity_take = quantityTake1
        obj.quantity_pr = quantityPQ
        obj.unit = unit1
        obj.product = product_item

        if description1:
            obj.description = description1
        else:
            obj.description = rqs.repair_type.name

        if machine1:
            obj.machine = machine1
        else:
            obj.machine = rqs.car.name + rqs.car.code #ใช้ในระบบงาน version ใหม่ดึงจาก car.name + car.code อันเก่าดึงจาก machine 10/10/2024

        if desireddate1:
            obj.desired_date = desireddate1
        else:
            obj.desired_date = rqs.desired_date
            
        if urgency1:
            obj.urgency = urgency1
        else:
            obj.urgency = rqs.urgency.id
        obj.save()

        ''' 24/10/2024 เปลี่ยน flow ออกใบจ่ายสินค้า จากการกดสร้างใบขอซื้อและใบจ่ายสินค้าภายในแทน
        ############# update invoice ##############
        have_iv = Invoice.objects.filter(requisit = rqs).exists()
        if have_iv:
            updateInvoiceAndItem(rqs, obj)
        else:
            CUInvoiceAndItem(rqs)
        '''

        user = {'id':obj.id,'name':obj.product_name,'description':obj.description,
        'quantity':obj.quantity,'quantity_take':obj.quantity_take,'machine':obj.machine,'desired_date':obj.desired_date,
        'unit':obj.unit, 'urgency':obj.urgency}

        data = {
            'user': user
        }
        return JsonResponse(data)

class DeleteCrudUser(View):
    def  get(self, request):
        id1 = request.GET.get('id', None)
        RequisitionItem.objects.get(id=id1).delete()
        data = {
            'deleted': True
        }
        return JsonResponse(data)

def editAllRequisition(request, requisition_id):
    active = request.session.get('company_code', 'ALL')
    bc = BaseBranchCompany.objects.get(code = active)
    users = RequisitionItem.objects.filter(requisition_id = requisition_id)
    requisition = Requisition.objects.get(id=requisition_id)
    try:
        pr = PurchaseRequisition.objects.get(id = requisition.purchase_requisition_id)
    except:
        pr = ""
            
    baseUrgency = BaseUrgency.objects.all()
    baseUnit = BaseUnit.objects.all()

    #หากมีการเบิกสินค้านี้ ของทะเบียนรถหรือเครื่องจักรเดียวกัน ภายใน 30, 90, 365
    distinct_products = {
        product : created 
        for product, created in RequisitionItem.objects.filter(
            ~Q(requisition_id=requisition_id),
            Q(requisit__rq_type__id=1) | Q(requisit__rq_type__id=2),
            requisit__created__lt=requisition.created,
            requisit__car=requisition.car,
            requisit__branch_company = requisition.branch_company
        ).values_list('product', 'requisit__created')
    }

    #set alert_level text ภายใน 30, 90, 365
    for item in users:
        created = distinct_products.get(item.product_id) if item.product_id else None #รายการที่ไม่ได้ผูกสินค้า (product = None) ไม่ต้องเช็ค
        if created:
            diff_days = (item.requisit.created - created).days
            if diff_days <= 30:
                item.alert_level = "***"
            elif diff_days <= 90:
                item.alert_level = "**"
            elif diff_days <= 365:
                item.alert_level = "*"
            else:
                item.alert_level = ""


    #form save
    form = RequisitionForm(request, instance=requisition)

    if request.method == 'POST':
        form = RequisitionForm(request, request.POST, request.FILES , instance=requisition)
        if form.is_valid():
            new_contact =  form.save()
            r_item = RequisitionItem.objects.filter(requisit = new_contact.pk)
            for i in r_item:
                i.description = new_contact.repair_type.name
                i.machine = new_contact.car.name
                i.desired_date = new_contact.desired_date
                i.urgency = new_contact.urgency.id
                i.save()
            try :
                obj = PurchaseRequisition.objects.get(requisition = new_contact.pk)
                obj.purchase_user_id = requisition.chief_approve_user_name
                obj.save()
            except PurchaseRequisition.DoesNotExist :
                pass

            #อัพเดทประเภทการซ่อม ในใบแจ้งซ่อม
            try:
                mas = Maintenance.objects.filter(id = new_contact.ma_id)
                for i in mas:
                    i.repair_type = new_contact.repair_type
                    i.save()
            except Maintenance.DoesNotExist:
                pass

            ''' 24/10/2024 เปลี่ยน flow ออกใบจ่ายสินค้า จากการกดสร้างใบขอซื้อและใบจ่ายสินค้าภายในแทน
            #crate or update invoid
            CUInvoiceAndItem(requisition)
            '''

            #ปุ่ม "บันทึกการแก้ไขและสร้างใบขอซื้อ": บันทึกแล้วไปสร้างใบขอซื้อ/ใบจ่ายสินค้าภายในต่อ (เฉพาะใบที่ยังรอดำเนินการ)
            if (request.POST.get('action') == 'save_create_pr'
                    and r_item.exists() #ต้องมีรายการสินค้าก่อน
                    and new_contact.invoice_id is None
                    and new_contact.purchase_requisition_id is None
                    and new_contact.is_edit):
                return redirect('CUInvoiceAndItem', new_contact.pk)

            #กลับหน้ารายการ แล้วเลื่อนไปที่แถวของใบนี้
            return redirect_list_focus('requisition', new_contact, request)

    context = {
        'form':form,
        'users': users,
        'requisition': requisition,
        #'chiefName' : chiefName,
        'pr': pr,
        'baseUrgency': baseUrgency,
        'baseUnit': baseUnit,
        #'requestName':requestName,
        'bc':bc,
        'requisitions_page':"tab-active",
        'requisitions_show':"show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }

    return render(request, "requisition/editAllRequisition.html", context)

def showRequisition(request, requisition_id, mode):
    active = request.session.get('company_code', 'ALL')
    bc = BaseBranchCompany.objects.get(code = active)

    items = RequisitionItem.objects.filter(requisition_id = requisition_id)
    requisition = Requisition.objects.get(id=requisition_id)
    try:
        pr = PurchaseRequisition.objects.get(id = requisition.purchase_requisition_id)
    except:
        pr = ""

    #หากมีการเบิกสินค้านี้ ของทะเบียนรถหรือเครื่องจักรเดียวกัน ภายใน 30, 90, 365
    distinct_products = {
        product : created 
        for product, created in RequisitionItem.objects.filter(
            ~Q(requisition_id=requisition_id),
            Q(requisit__rq_type__id=1) | Q(requisit__rq_type__id=2),
            requisit__created__lt=requisition.created,
            requisit__car=requisition.car,
            requisit__branch_company = requisition.branch_company
        ).values_list('product', 'requisit__created')
    }

    #set alert_level text ภายใน 30, 90, 365
    for item in items:
        created = distinct_products.get(item.product_id) if item.product_id else None #รายการที่ไม่ได้ผูกสินค้า (product = None) ไม่ต้องเช็ค
        if created:
            diff_days = (item.requisit.created - created).days
            if diff_days <= 30:
                item.alert_level = "***"
            elif diff_days <= 90:
                item.alert_level = "**"
            elif diff_days <= 365:
                item.alert_level = "*"
            else:
                item.alert_level = ""
            
    baseUrgency = BaseUrgency.objects.all()
    baseUnit = BaseUnit.objects.all()

    page = requisitionPageMode(mode)
    show = requisitionShowMode(mode)

    context = {
        'items': items,
        'requisition': requisition,
        'pr': pr,
        'baseUrgency': baseUrgency,
        'baseUnit': baseUnit,
        'bc':bc,
        page:"tab-active",
        show:"show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }

    return render(request, "requisition/showRequisition.html", context)


@login_required(login_url='signIn')
def viewPR(request):
    active = request.session.get('company_code', 'ALL')

    #ถ้า user login เป็นจัดซื้อ
    isPurchasing = is_purchasing(request.user)
    isSupplies = is_supplies(request.user)

    #ถ้าเป็นจัดซื้อให้ดึงมาเฉพาะที่ ผู้ขอซื้อ กับ ผู้อนุมัติ อนุมัติแล้ว
    if isPurchasing:
        data = PurchaseRequisition.objects.filter(purchase_status_id = 2, approver_status_id = 2, organizer = request.user , is_complete = 0, branch_company__code = active)
        if isSupplies:
            #อยู่ทั้งกลุ่มจัดซื้อและพัสดุ: เห็นใบแบบร่างของบริษัทด้วย (เงื่อนไขเดียวกับที่กลุ่มพัสดุเห็น)
            #ไม่งั้นใบที่กดขอเปลี่ยนแปลงรายละเอียด/บันทึกแบบร่างไว้จะหาไม่เจอในหน้านี้
            data = data | PurchaseRequisition.objects.filter(Q(purchase_status_id = 1) | Q(approver_status_id = 1) & ~Q(purchase_status_id = 3), is_draft = True, is_complete = 0, branch_company__code = active)
        #requisit = PurchaseRequisition.objects.filter(purchase_status_id = 2, approver_status_id = 2, organizer = request.user, is_complete = 0).values("requisition")
        #ri_not_used = RequisitionItem.objects.filter(is_used = False, quantity_pr__gt=0, requisit__in = requisit).defer('requisition_id', 'product_name', 'urgency')
    else:
        data = PurchaseRequisition.objects.filter(Q(purchase_status_id = 1) | Q(approver_status_id = 1) & ~Q(purchase_status_id = 3), is_complete = 0 , branch_company__code = active)
        #requisit = PurchaseRequisition.objects.filter(Q(purchase_status_id = 1) | Q(approver_status_id = 1) & ~Q(purchase_status_id = 3), is_complete = 0).values("requisition")
        #ri_not_used = RequisitionItem.objects.filter(is_used = False, quantity_pr__gt=0, requisit__in = requisit).defer('requisition_id', 'product_name', 'urgency')

    rejected = PurchaseRequisition.objects.filter(Q(purchase_status_id = 3) | Q(approver_status_id = 3), branch_company__code = active)

    #กรองข้อมูล
    myFilter = PurchaseRequisitionFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter, rejected)
    if suggest:
        return suggest
    data = myFilter.qs
    rejected = PurchaseRequisitionFilter(request.GET, queryset = rejected).qs

    #แท็ป กำลังดำเนินการ (ไม่ใช่แบบร่าง) / แบบร่าง / ไม่อนุมัติ เห็นทุกคนที่ไม่ใช่กลุ่มจัดซื้อ (รวมคนที่อยู่ทั้งกลุ่มจัดซื้อและพัสดุ)
    #กลุ่มจัดซื้ออย่างเดียวเห็นแค่รายการกำลังดำเนินการ (ไม่รวมแบบร่าง)
    showDraftTabs = not isPurchasing or isSupplies
    if showDraftTabs:
        data, tab_context = split_draft_tab(request, data, rejected)
    else:
        data, tab_context = data.filter(is_draft = False), {'tab': 'process'}

    baseUrgency = BaseUrgency.objects.all()
    #สร้าง page (?focus=<id> หลังบันทึก: เปิดหน้าที่มีใบนั้นอยู่ แล้วเลื่อนไปที่แถว)
    p = Paginator(data, 10)
    page, focus_id = focus_page(request, data, p)
    dataPage = p.get_page(page)

    #แท็ปไม่อนุมัติ: ปุ่มขอเปลี่ยนแปลงรายละเอียดรายการ (สิทธิ/เงื่อนไขเดียวกับหน้า showPR และ requestPRReApprove)
    if tab_context['tab'] == 'reject':
        for pr in dataPage:
            pr.can_re_approve = can_request_pr_re_approve(request.user, pr) and not is_pr_item_in_cp_or_po(pr)

    context = {
                'prs':dataPage,
                'focus_id':focus_id,
                'filter':myFilter,
                #หน้าตาแบบจัดซื้อ (สินค้าที่ยังไม่ได้ซื้อ, ปุ่มสร้างใบ CM/PO) ใช้เฉพาะแท็ปกำลังดำเนินการ
                #คนที่อยู่ทั้งกลุ่มจัดซื้อและพัสดุ แท็ปแบบร่าง/ไม่อนุมัติ ใช้หน้าตาแบบพัสดุ
                'isPurchasing':isPurchasing and tab_context['tab'] == 'process',
                'isSupplies':isSupplies,
                #แก้ไขใบขอซื้อแบบร่างที่ขอเปลี่ยนแปลงรายละเอียด (reApprovePR) เฉพาะกลุ่มพัสดุ — server เช็คบริษัทซ้ำใน can_request_pr_re_approve
                'canReApprovePR': isSupplies,
                'showDraftTabs':showDraftTabs,
                'baseUrgency':baseUrgency,
                'pr_page': "tab-active",
                'pr_show': "show",
                active :"active show",
                "colorNav":"enableNav",
                **tab_context,
              }

    return render(request,'purchaseRequisition/viewPR.html',context)

def preparePR(request):
    active = request.session.get('company_code', 'ALL')
    requisitions = Requisition.objects.filter(Q(invoice_id__isnull = True) & Q(purchase_requisition_id__isnull = True) & Q(is_edit = True), branch_company__code = active)
    #แสดงเฉพาะใบขอเบิกที่มีรายการสินค้าแล้ว (ใบที่ยังไม่มี item สร้างใบขอซื้อไม่ได้)
    requisitions = requisitions.filter(Exists(RequisitionItem.objects.filter(requisit = OuterRef('pk'))))

    #สร้าง page
    paginator = Paginator(requisitions,10) #หมายถึงให้แสดงสินค้า 4 ต่อ 1 หน้า
    try:
        page = int(request.GET.get('page', '1')) #กำหนดหมายเลขหน้าแรกเปน str แล้วแปลงเปน int
    except:
        page = 1 #กำหนดหมายเลขหน้าเริ่มแรกเปน 1

    #กำหนดจำนวนชิ้นต่อหน้า
    try:
        dataPage = paginator.page(page)
    except (EmptyPage, InvalidPage):
        dataPage = paginator.page(paginator.num_pages)

    context = {
        'requisitions':dataPage,
        'pr_page': "tab-active",
        'pr_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request,'purchaseRequisition/preparePR.html', context)

def is_purchasing(user):
    return user.groups.filter(name='จัดซื้อ').exists()

def is_supplies(user):
    return user.groups.filter(name='พัสดุ').exists()

def is_edit_po_id(user):
    return user.groups.filter(name='แก้ไขรหัสใบสั่งซื้อ').exists()

def is_edit_approver_user_po(user):
    return user.groups.filter(name='แก้ไขผู้อนุมัติใบสั่งซื้อ').exists()

def can_edit_approver_user_po(user, is_from_cp, is_re_approve=False):
    """ใครเลือก/แก้ผู้อนุมัติใบสั่งซื้อได้บ้าง

    - ใบสั่งซื้อที่ออกจากใบเปรียบเทียบราคา (CP) ปิดตายทุกคน รวมฉบับแก้ไข (is_re_approve) เพราะ flow ดึง
      approver_user จากใบ CP มาใส่ให้อัตโนมัติ (ฉบับแก้ไขเปลี่ยนได้ทางปุ่มดึงข้อมูลจากใบเปรียบเทียบราคาเท่านั้น)
      is_re_approve คงไว้ให้ผู้เรียกเดิม ไม่มีผลแล้ว
    - ใบสั่งซื้อที่ออกจากใบขอซื้อ (PR) เปิดให้กลุ่ม 'จัดซื้อ' และกลุ่ม
      'แก้ไขผู้อนุมัติใบสั่งซื้อ' เลือกผู้อนุมัติเองได้
    """
    if is_from_cp:
        return False
    return is_edit_approver_user_po(user) or is_purchasing(user)

#ถ้ามีสิทธิดูรายงานของบริษัททั้งหมด
def is_view_report_all(user):
    return user.groups.filter(name='ดูรายงานของบริษัททั้งหมด').exists()

def is_edit_new_old(user):
    return user.groups.filter(name='NewOld').exists()

def is_edit_change_exist(user):
    return user.groups.filter(name='ChangeExist').exists()

def is_edit_new_old_distributor(user):
    return user.groups.filter(name='NewOldDistributor').exists()

def is_del_iv(user):
    return user.groups.filter(name='DeleteInvoice').exists()

def is_change_car_ma(user):
    return user.groups.filter(name='ChangeCarMA').exists()

def is_re_pr(user):
    return user.groups.filter(name='rePR').exists()

#ถ้ามีสิทธิดูรายงาน po approve
def is_po_approve_report(user):
    return user.groups.filter(name='PoApprove').exists()

def is_special_approver_cp(cp_id):
    bp = BasePermission.objects.get(codename='CASCP')
    return ComparisonPriceDistributor.objects.filter(cp = cp_id, is_select = True, amount__range=(bp.ap_amount_min, bp.ap_amount_max), cp__cm_type_id__isnull = True).exists()

def searchExaminerAndApproverUser(request):
    if 'select_bidder_id' in request.GET and 'cp_id' in request.GET:
        select_bidder_id = request.GET.get('select_bidder_id')
        cp_id = request.GET.get('cp_id')
        cm_type =  request.GET.get('cm_type')

        cpd = ComparisonPriceDistributor.objects.get(distributor__id = select_bidder_id, cp = cp_id)

        user_examiner =  findExaminerUserComparisonPrice(request, cpd.id, cm_type)
        user_approve = findApproveUserComparisonPrice(request, cpd.id, cm_type)
        
    data = {
        'user_examiner_list': list(user_examiner),
        'user_approve_list': list(user_approve),
    }
    return JsonResponse(data)

def searchRepairType(request):
    if 'rq_type' in request.GET:
        rq_type = request.GET.get('rq_type')

        base_repair_type = BaseRepairType.objects.filter(Q(rq_type = rq_type)| Q(rq_type = 4)).values('id', 'name')
        
    data = {
        'repair_type_list': list(base_repair_type),
    }
    return JsonResponse(data)

def searchExpenseDept(request):
    if 'agency' in request.GET:
        agency = request.GET.get('agency')

        base_expense_dep =  BaseExpenseDepartment.objects.filter(agency = agency).values('id', 'name')
        
    data = {
        'expense_dept_list': list(base_expense_dep),
    }
    return JsonResponse(data)

def setDataProductExpress(request):
    active = request.session.get('company_code', 'ALL')

    if 'id_product' in request.GET:
        id_product = request.GET.get('id_product')

        have_product = None
        exp_name = None
        exp_unit = None
        exp_alert = None
        
        try:
            have_product =  Product.objects.filter(id = id_product).exists()
            exp_product =  Product.objects.get(id = id_product)
            exp_name = exp_product.name
            if exp_product.unit:
                exp_unit = exp_product.unit.id
        except Product.DoesNotExist:
            exp_alert = "ไม่มีรหัสสินค้า '"+ str(id_product) +"' ในระบบ"

        try:
            if have_product:
                last_rq = RequisitionItem.objects.filter(requisit__branch_company__code = active, product__id = id_product).order_by('-id')[0]
                
                formatted_quantity = str(int(last_rq.quantity)) if last_rq.quantity == int(last_rq.quantity) else str(last_rq.quantity)
                exp_alert = "เบิกรายการนี้ล่าสุด วันที่ " + str(datetime.datetime.strptime(str(last_rq.created), "%Y-%m-%d").strftime("%d/%m/%Y")) + " จำนวน " + str(formatted_quantity) + " " + last_rq.unit
        except:
            exp_alert = None
        
    data = {
        'have_product': have_product,
        'exp_name': exp_name,
        'exp_unit': exp_unit,
        'exp_alert': exp_alert,
    }
    return JsonResponse(data)

def findComparisonPriceAmountPermissionPosition(cpd, codenames, company_in):
    '''
    หา position ที่มีสิทธิตรวจสอบ/อนุมัติใบเปรียบเทียบตามช่วงยอดเงิน โดยยึด "บริษัท" เป็นเกณฑ์ด้วย

    BasePermission ไม่มีฟิลด์บริษัท ความสัมพันธ์กับบริษัทอยู่ที่ PositionBasePermission.branch_company
    ดังนั้นต้องกรอง codename + ช่วงยอดเงิน + บริษัท บนแถว PositionBasePermission เดียวกัน
    เพื่อไม่ให้สิทธิของบริษัทอื่นที่ช่วงยอดเงินซ้อนทับกันถูกเลือกมาผิด (เช่น CAECP5/CAACP5 ของบริษัท 09
    ที่ช่วงยอดเงินซ้อนกับ CAECP2/CAACP2 ของบริษัทอื่น)
    '''
    # ใช้บริษัทของใบเปรียบเทียบเป็นเกณฑ์ ถ้าไม่มีค่อย fallback เป็นบริษัทที่ผู้ใช้มองเห็น
    cp_company_code = None
    if cpd.cp is not None and cpd.cp.branch_company is not None:
        cp_company_code = cpd.cp.branch_company.code

    if cp_company_code:
        branch_filter = Q(branch_company__code = cp_company_code)
    else:
        branch_filter = Q(branch_company__code__in = company_in)

    return PositionBasePermission.objects.filter(
        branch_filter,
        base_permission__codename__in = codenames,
        base_permission__ap_amount_min__lte = cpd.amount,
        base_permission__ap_amount_max__gte = cpd.amount,
    ).values('position_id')

def findExaminerUserComparisonPrice(request, cpd_id, cm_type):
    active = request.session.get('company_code', 'ALL')

    try:
        company_in = findCompanyIn(request)
    except:
        company_in = BaseBranchCompany.objects.filter(code = active).values('code')

    cpd = ComparisonPriceDistributor.objects.get(id = cpd_id)
    if cm_type == '1' or cm_type == '2':
        if cm_type == '1':
            permiss = BasePermission.objects.get(codename = 'CAECPD')
        elif cm_type == '2':
            permiss = BasePermission.objects.get(codename = 'CAECPA')
        position = PositionBasePermission.objects.filter(base_permission = permiss.id, branch_company__code__in = company_in).values('position_id')
    else:
        position = findComparisonPriceAmountPermissionPosition(
            cpd,
            ['CAECP1','CAECP2','CAECP3','CAECP4','CAECP5','CAECP6'],
            company_in,
        )
    user = UserProfile.objects.filter(position__in = position, branch_company__code = active).values('user__id', 'user__first_name','user__last_name')

    return user

def findApproveUserComparisonPrice(request, cpd_id, cm_type):
    active = request.session.get('company_code', 'ALL')

    try:
        company_in = findCompanyIn(request)
    except:
        company_in = BaseBranchCompany.objects.filter(code = active).values('code')

    cpd = ComparisonPriceDistributor.objects.get(id = cpd_id)
    if cm_type == '1' or cm_type == '2':
        if cm_type == '1':
            permiss = BasePermission.objects.get(codename = 'CAACPD')
        elif cm_type == '2':
            permiss = BasePermission.objects.get(codename = 'CAACPA')
        position = PositionBasePermission.objects.filter(base_permission = permiss.id, branch_company__code__in = company_in).values('position_id')
    else:
        position = findComparisonPriceAmountPermissionPosition(
            cpd,
            ['CAACP1','CAACP2','CAACP3','CAACP4','CAACP5','CAACP6'],
            company_in,
        )
    user = UserProfile.objects.filter(position__in = position, branch_company__code = active).values('user__id', 'user__first_name','user__last_name')

    return user

def calculateSumQuantityCPItem(r_item, cp):
    quantity_cp_item = None
    #ค้นหาจำนวนสินค้าในใบเปรียบเทียบเพื่อดูว่าดึงสินค้าจากใบขอซื้อไปใช้หมดหรือยัง
    cp_item_query = ComparisonPriceItem.objects.filter(item = r_item, cp = cp)
    quantity_cp_item = cp_item_query.aggregate(Sum('quantity'))
    sum_cp_item = quantity_cp_item['quantity__sum'] if cp_item_query else Decimal(0.00)
    return sum_cp_item

def calculateSumQuantityPOItem(r_item, po):
    quantity_po_item = None
    #ค้นหาจำนวนสินค้าในใบสั่งซื้อเพื่อดูว่าดึงสินค้าจากใบขอซื้อไปใช้หมดหรือยัง
    po_item_query = PurchaseOrderItem.objects.filter(item = r_item, po = po, po__cp__isnull = True, po__is_cancel = False)
    quantity_po_item = po_item_query.aggregate(Sum('quantity'))
    sum_po_item = quantity_po_item['quantity__sum'] if po_item_query else Decimal(0.00)
    return sum_po_item


def calculateSumQuantityCPAndPOItem(r_item):
    quantity_cp_item = None
    quantity_po_item = None

    #ค้นหาจำนวนสินค้าในใบเปรียบเทียบเพื่อดูว่าดึงสินค้าจากใบขอซื้อไปใช้หมดหรือยัง
    cp_item_query = (
        ComparisonPriceItem.objects.filter(item=r_item)
        .values('cp')
        .annotate(max_quantity=Max('quantity'))#Take the maximum quantity for each 'cp'
    )
    total_sum = cp_item_query.aggregate(total_sum=Sum('max_quantity'))['total_sum']
    sum_cp_item = total_sum if total_sum else Decimal(0.00)

    #ค้นหาจำนวนสินค้าในใบสั่งซื้อเพื่อดูว่าดึงสินค้าจากใบขอซื้อไปใช้หมดหรือยัง
    po_item_query = PurchaseOrderItem.objects.filter(item = r_item, po__cp__isnull = True, po__is_cancel = False).values('po').distinct()
    quantity_po_item = po_item_query.aggregate(Sum('quantity'))
    sum_po_item = quantity_po_item['quantity__sum'] if po_item_query else Decimal(0.00)

    return sum_cp_item + sum_po_item

def get_bool(str):
    if str == 'True':
        bol  = True
    elif str == 'False':
        bol =  False
    return bol

def createPR(request, requisition_id):
    active = request.session.get('company_code', 'ALL')
    bc = BaseBranchCompany.objects.get(code = active)

    company = BaseBranchCompany.objects.get(code = active)

    items= RequisitionItem.objects.filter(requisition_id = requisition_id, quantity_pr__gt=0)
    requisition = Requisition.objects.filter(id=requisition_id).first()
    if requisition is None:
        return redirect('viewPR')
    if requisition.purchase_requisition_id is not None:
        #ใบขอเบิกนี้ออกใบขอซื้อแล้ว (เช่น กดบันทึกซ้ำ/ดับเบิลคลิก หรือกดย้อนกลับแล้วส่งอีกครั้ง) ไปหน้า purchaseRequisition/
        if request.method == 'POST':
            messages.info(request, "ใบขอเบิก " + str(requisition.ref_no) + " ออกใบขอซื้อ " + str(requisition.pr_ref_no) + " แล้ว")
        return redirect('viewPR')

    baseUrgency = BaseUrgency.objects.all() #ระดับความเร่งด่วน
    baseUnit = BaseUnit.objects.all()
    #หา id express
    baseProduct = Product.objects.all().values('id', 'name')

    #ถ้า user login เป็นจัดซื้อ
    isPurchasing = is_purchasing(request.user)
        
    #หาจำนวนสินค้าทั้งหมด
    quantityTotal = 0
    for item in items:
        quantityTotal += item.quantity_pr

    #หาว่ามีใบจ่ายสินค้าภายในหรือไม่
    try:
        iv = Invoice.objects.get(requisit__id = requisition_id)
    except Invoice.DoesNotExist:
        iv = None

    '''24-07-2024 เปลี่ยนเป็นดึงจาก หมายเหตุ/เหตุผล ของใบขอเบิกแทน
    try:
        first_items = RequisitionItem.objects.filter(requisition_id = requisition_id, quantity_pr__gt=0).first()
        description = first_items.description
    except:
        description = ""
    '''
        
    #form
    form = PurchaseRequisitionForm(request, request.POST or None, initial={'note': requisition.note, 'branch_company': company, 'organizer': requisition.organizer,})
    if form.is_valid():
      #ล็อกแถวใบขอเบิกระหว่างสร้างใบขอซื้อ กันคำขอที่ส่งมาพร้อมกัน (ดับเบิลคลิก) สร้างใบขอซื้อซ้ำ
      with transaction.atomic():
        locked = Requisition.objects.select_for_update().get(id = requisition_id)
        if locked.purchase_requisition_id is not None:
            messages.info(request, "ใบขอเบิก " + str(locked.ref_no) + " ออกใบขอซื้อ " + str(locked.pr_ref_no) + " แล้ว")
            return redirect('viewPR')
        #save id express
        bool = saveIdExpressPR(request)
        if bool is None:
            #save PR
            new_contact = form.save()

            #save requisition ใน purchase_requisition_id
            new_contact.requisition = requisition
            new_contact.purchase_status_id = 1 #กำหนดค่าเริ่มต้น
            new_contact.purchase_user_id = requisition.chief_approve_user_name
            # set ให้ผู้ขอซื้ออนุมัติมาเลย
            new_contact.purchase_status_id = 2
            new_contact.purchase_update = datetime.datetime.now()

            new_contact.approver_status_id = 1 #กำหนดค่าเริ่มต้น
            #พัสดุ
            new_contact.stockman_user_id = request.user.id
            new_contact.stockman_update = datetime.datetime.now()
            #แบบร่างยังไม่ส่งไปหาผู้อนุมัติ
            new_contact.is_draft = is_save_draft(request)

            new_contact.save()

            #save purchase_requisition_id ใน requisition
            obj = Requisition.objects.get(id = requisition_id)
            obj.purchase_requisition_id = new_contact.pk
            obj.organizer = new_contact.organizer
            obj.pr_ref_no = new_contact.ref_no
            obj.save()

            if new_contact.is_draft:
                messages.info(request, "บันทึกแบบร่างใบขอซื้อ " + str(new_contact.ref_no) + " เรียบร้อยแล้ว")
            else:
                messages.info(request, "สร้างใบขอซื้อ " + str(new_contact.ref_no) + " เรียบร้อยแล้ว")
            if iv:
                messages.success(request, "สร้างใบจ่ายสินค้าภายใน " + str(iv.ref_no)+ " เรียบร้อยแล้ว")
            #ทั้งบันทึกแบบร่างและบันทึกและส่งอนุมัติ กลับไปหน้า purchaseRequisition/ แล้วเลื่อนไปที่แถวของใบนี้
            return redirect_list_focus('viewPR', new_contact)
        else:
            messages.error(request, "รหัสวัสดุ/อุปกรณ์ไม่ถูกต้อง กรุณาเลือกสินค้าจากรายการอีกครั้ง")
            return HttpResponseRedirect(reverse('createPR', args=(requisition_id,)))

    #ที่อยู่และหัวบริษัท
    company = BranchCompanyBaseAdress.objects.filter(branch_company__code = active ).first()

    #context
    context = {
        'items':items,
        'requisition':requisition,
        'quantityTotal': quantityTotal,
        'baseUrgency': baseUrgency,
        'baseUnit': baseUnit,
        'form':form,
        'baseProduct':baseProduct,
        'isPurchasing':isPurchasing,
        'company':company,
        'bc':bc,
        'pr_page': "tab-active",
        'create_mode': True,
        'pr_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request,'purchaseRequisition/createPR.html', context)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def createCMorPO(request, pr_id):
    active = request.session.get('company_code', 'ALL')
    bc = BaseBranchCompany.objects.get(code = active)

    try:
        company = BaseBranchCompany.objects.get(code = request.session.get('company_code', 'ALL'))
    except:
        return redirect('signOut')

    pr = PurchaseRequisition.objects.get(id=pr_id)

    items= RequisitionItem.objects.filter(requisition_id = pr.requisition.id, quantity_pr__gt=0)
    
    #หาจำนวนของที่ซื้อไปแล้ว
    itemUseQuantity = []
    for i in items:
        quantity = calculateSumQuantityCPAndPOItem(i)
        itemUseQuantity.append(quantity)
        #ยังไม่ได้ซื้อ = จำนวนในใบขอซื้อ - ซื้อแล้ว (ตัวเลขเดียวกับช่อง ซื้อแล้ว ในหน้านี้) ไม่ต่ำกว่า 0
        remain = (i.quantity_pr or 0) - (quantity or 0)
        i.remain_quantity = remain if remain > 0 else 0

    requisition = Requisition.objects.get(id=pr.requisition.id)
    baseUrgency = BaseUrgency.objects.all()
    baseUnit = BaseUnit.objects.all()
    #หา id express
    baseProduct = Product.objects.all().values('id', 'name')

    #หาจำนวนสินค้าทั้งหมด
    quantityTotal = 0
    for item in items:
        quantityTotal += item.quantity_pr
    
    listItem = request.POST.getlist('choices')

    if request.method=='POST' and 'btnformCM' in request.POST:
        cp = ComparisonPrice.objects.create(
            organizer = request.user,
            approver_status_id = 1,
            examiner_status_id = 1,
            branch_company = pr.branch_company,
            address_company = pr.address_company,
            note = pr.note,
        )
        cp.save()

        cpd = ComparisonPriceDistributor.objects.create(
            cp_id = cp.id,
            vat_type_id = 0
        )
        cpd.save()
        for i in listItem:
            #บอกสถานะว่าใช้ไปใน CM หรือ PR แล้ว
            ri = RequisitionItem.objects.get(id = i)
            sum_po_cp = calculateSumQuantityCPAndPOItem(ri)
            remain = ri.quantity_pr - sum_po_cp #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022

            try:
               b_unit =  BaseUnit.objects.filter(name = ri.unit).first()
            except BaseUnit.DoesNotExist:
               b_unit = ri.product.unit

            #สร้าง ComparisonPriceItem ใหม่
            item = ComparisonPriceItem.objects.create(
                item_id = i,
                bidder_id = cpd.id,
                cp = cp.id,
                quantity = remain,
                unit = b_unit
            )
            item.save()

            ri.is_used = True#save ว่าใช้ไปแล้ว
            ri.quantity_used = calculateSumQuantityCPAndPOItem(ri)#save จำนวนสินค้าที่ใช้ไปแล้ว
            ri.save()
            
        #check สินค้าว่าดึงไปทำหมดไหม
        checkRequisitionItemAllUsed(pr.requisition)
        return HttpResponseRedirect(reverse('editComparePricePOItemFromPR', args=(cp.id, cpd.id)))
    
    if request.method=='POST' and 'btnformPO' in request.POST:
        po = PurchaseOrder.objects.create(
            stockman_user = request.user,
            approver_status_id = 1,
            vat_type_id = 0,
            pr = pr,
            branch_company = pr.branch_company,
            address_company = pr.address_company,
        )
        po.save()

        for i in listItem:
            #บอกสถานะว่าใช้ไปใน CM หรือ PR แล้ว
            ri = RequisitionItem.objects.get(id = i)
            sum_po_cp = calculateSumQuantityCPAndPOItem(ri)#คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
            remain = ri.quantity_pr - sum_po_cp

            try:
               b_unit =  BaseUnit.objects.filter(name = ri.unit).first()
            except BaseUnit.DoesNotExist:
               b_unit = ri.product.unit 
            
            #สร้าง PurchaseOrderItem ใหม่
            item = PurchaseOrderItem.objects.create(
                item_id = i,
                quantity = remain,
                po_id = po.id,
                unit = b_unit
            )
            item.save()

            ri.is_used = True#save ว่าใช้ไปแล้ว
            ri.quantity_used = calculateSumQuantityCPAndPOItem(ri)#save จำนวนสินค้าที่ใช้ไปแล้ว
            ri.save()

        #check สินค้าว่าดึงไปทำหมดไหม
        checkRequisitionItemAllUsed(pr.requisition)
        #กรอกข้อมูลผู้จำหน่าย ประเมินร้านค้า และรายการสินค้าในหน้าเดียว (editPOItem)
        return redirect('editPOItem', po_id = po.id, isFromPR = 'True', isReApprove = 'False')

    context = {
        'items':items,
        'itemUseQuantity': itemUseQuantity,
        'requisition':requisition,
        'quantityTotal': quantityTotal,
        'baseUrgency': baseUrgency,
        'baseProduct':baseProduct,        
        'pr': pr,
        'bc': bc,
        'pr_page': "tab-active",
        'pr_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request,'purchaseRequisition/createCMorPO.html',context)

def checkRequisitionItemAllUsed(requisit_id):
    #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
    try:
        check_item = RequisitionItem.objects.filter(requisit = requisit_id, is_used = False).distinct()
        try:
            pr = PurchaseRequisition.objects.get(requisition = requisit_id)
            if not check_item:
                pr.is_complete = True
            else:
                pr.is_complete = False
            pr.save()
        except:
            pass
    except RequisitionItem.DoesNotExist:
        pass

def removePR(request, pr_id):
    pr = PurchaseRequisition.objects.get(id = pr_id)
    requisition = Requisition.objects.get(purchase_requisition_id = pr_id)
    #set อ้างอิง pr = None
    requisition.purchase_requisition_id = None
    requisition.pr_ref_no = None

    #ลบใบจ่ายสินค้าภายใน auto
    try:
        iv = Invoice.objects.get(requisit = requisition)
        iv_items = InvoiceItem.objects.filter(iv = iv)
        iv_items.delete()
        iv.delete()

        #set อ้างอิง iv = None
        requisition.invoice_id = None
        requisition.iv_ref_no = None

    except Invoice.DoesNotExist:
        pass
    
    requisition.is_edit = True
    requisition.save()
    
    pr.delete()
    return redirect('viewPR')

def editPR(request, pr_id):
    active = request.session.get('company_code', 'ALL')
    pr = PurchaseRequisition.objects.get(id=pr_id)
    bc = BaseBranchCompany.objects.get(code = pr.branch_company)
    form = PurchaseRequisitionForm(request, instance=pr)

    items= RequisitionItem.objects.filter(requisition_id = pr.requisition.id, quantity_pr__gt=0)
    requisition = Requisition.objects.get(id=pr.requisition.id)
    baseUrgency = BaseUrgency.objects.all()
    baseUnit = BaseUnit.objects.all()
    #หา id express
    baseProduct = Product.objects.all().values('id', 'name')

    #หาจำนวนสินค้าทั้งหมด
    quantityTotal = 0
    for item in items:
        quantityTotal += item.quantity_pr

    if request.method == 'POST':
        form = PurchaseRequisitionForm(request, request.POST, instance=pr)
        if form.is_valid():
            new_contact = form.save(commit = False)
            #บันทึกแบบร่าง หรือ บันทึกและส่งอนุมัติ ได้เฉพาะใบที่ยังรออนุมัติ (อนุมัติ/ไม่อนุมัติแล้วไม่เปลี่ยน)
            if new_contact.approver_status_id == 1:
                new_contact.is_draft = is_save_draft(request)
            new_contact.save()
            #save id express
            saveIdExpressPR(request)

            #ทั้งบันทึกแบบร่างและบันทึกและส่งอนุมัติ กลับไปหน้า purchaseRequisition/ แล้วเลื่อนไปที่แถวของใบนี้
            return redirect_list_focus('viewPR', new_contact, request)

    context = {
        'items':items,
        'requisition':requisition,
        'quantityTotal': quantityTotal,
        'baseUrgency': baseUrgency,
        'baseUnit': baseUnit,
        'form':form,
        'baseProduct':baseProduct,
        'pr': pr,
        'bc': bc,
        'create_mode': False,
        'pr_page': "tab-active",
        'pr_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, "purchaseRequisition/createPR.html", context)

#หน้าอนุมัติใบขอซื้อ (editPRApprove) โหลดหน้านี้ใน iframe เพื่อปริ้น อนุญาตเฉพาะเว็บเดียวกัน
@xframe_options_sameorigin
def showPR(request, pr_id, mode):
    active = request.session.get('company_code', 'ALL')

    pr = PurchaseRequisition.objects.get(id=pr_id)
    bc = BaseBranchCompany.objects.get(code = pr.branch_company)

    items= RequisitionItem.objects.filter(requisition_id = pr.requisition.id, quantity_pr__gt=0)
    requisition = Requisition.objects.get(id=pr.requisition.id)
    baseUrgency = BaseUrgency.objects.all()
    baseUnit = BaseUnit.objects.all()
    #หา id express
    baseProduct = Product.objects.all().values('id', 'name')

    #หาจำนวนสินค้าทั้งหมด
    quantityTotal = 0
    for item in items:
        quantityTotal += item.quantity_pr

    page = PRPageMode(mode)
    show = PRShowMode(mode)

    #ถ้า user login เป็นจัดซื้อ
    isPurchasing = is_purchasing(request.user)
    #ถ้า user login เป็นจัดซื้อ
    isSupplies = is_supplies(request.user)

    is_staff = False
    if isPurchasing or isSupplies:
        is_staff = True

    # re approver แสดงเฉพาะหน้า history complete และ history incomplete เท่านั้น
    isReApprove = False
    if (mode == 4 or mode == 5) and (isPurchasing or isSupplies):
        isReApprove = True

    # re pr นำรายการใบขอซื้อกลับมาทำใหม่ โดยไม่จำเป็นต้องทำการอนุมัติใหม่
    '''
    isRePr = False
    if (mode == 4 or mode == 5) and isPurchasing and pr.organizer.id == request.user.id and pr.approver_status.id == 2:
        isRePr = True    
    '''

    #ตรวจว่ายังมี item ที่เหลือจำนวนให้ซื้อใหม่ได้อยู่หรือไม่
    isHasRemainItem = False
    for i in items:
        if i.quantity_pr - calculateSumQuantityCPAndPOItem(i) > 0:
            isHasRemainItem = True
            break

    #ต้องเป็นใบที่เกิดจากการ CLOSE เท่านั้น (มี stamp C# นำหน้า note)
    isFromClose = bool(pr.note) and pr.note[:2] == 'C#'

    #ต้องเป็นผู้จัดทำ (organizer) ของใบขอซื้อนี้
    isOrganizer = pr.organizer_id == request.user.id

    #ต้องเป็นผู้จัดทำ, มาจากการ CLOSE และยังมีรายการคงเหลือ
    isRePr = isOrganizer and isFromClose and isHasRemainItem

    #ปุ่ม ขอเปลี่ยนแปลงรายละเอียดรายการ: ใบที่อนุมัติแล้ว หรือไม่อนุมัติ (ผู้อนุมัติ/ผู้ขอซื้อ) เหมือนแท็ปไม่อนุมัติในหน้า viewPR
    #ซ่อนถ้าสินค้าถูกดึงไปออกใบเปรียบเทียบราคา/ใบสั่งซื้อแล้ว (เงื่อนไขเดียวกับ requestPRReApprove)
    isItemInCPorPO = False
    canRequestReApprovePR = False
    if (pr.approver_status_id in (2, 3) or pr.purchase_status_id == 3) and isSupplies:
        isItemInCPorPO = is_pr_item_in_cp_or_po(pr)
        canRequestReApprovePR = not isItemInCPorPO

    #ที่อยู่และหัวบริษัท
    company = BranchCompanyBaseAdress.objects.filter(branch_company__code = active).first()
    form = RequisitionMemorandumForm(instance=requisition)
    pr_form = PurchaseRequisitionAddressCompanyForm(instance=pr)
    pro_form = PurchaseRequisitionOrganizerForm(request, instance=pr)

    if request.method == 'POST' and 'btnformR' in request.POST:
        form = RequisitionMemorandumForm(request.POST, request.FILES, instance=requisition)
        if form.is_valid():
            form.save()
            return redirect('viewPRHistory')

    if request.method == 'POST' and 'btnformPR' in request.POST:
        pr_form = PurchaseRequisitionAddressCompanyForm(request.POST, request.FILES, instance=pr)
        if pr_form.is_valid():
            pr_form.save()
            return redirect('showPR', pr_id = pr.id , mode = mode)
    
    if request.method == 'POST' and 'btnformPRO' in request.POST:
        pro_form = PurchaseRequisitionOrganizerForm(request, request.POST, request.FILES, instance=pr)
        if pro_form.is_valid():
            pro_form.save()
            return redirect('viewPRHistory')

    context = {
            'items':items,
            'requisition':requisition,
            'quantityTotal': quantityTotal,
            'baseUrgency': baseUrgency,
            'baseUnit': baseUnit,
            'baseProduct':baseProduct,
            'pr': pr,
            'isPurchasing': isPurchasing,
            'isSupplies': isSupplies,
            'is_staff': is_staff,
            'isItemInCPorPO': isItemInCPorPO,
            'canRequestReApprovePR': canRequestReApprovePR,
            'bc':bc,
            'create_mode': False,
            page: "tab-active",
            show: "show",
            'form':form,
            'pr_form': pr_form,
            'pro_form': pro_form,
            'isReApprove': isReApprove,
            'isRePr':isRePr,
            active :"active show",
			"disableTab":"disableTab",
			"colorNav":"disableNav"
    }

    return render(request, "purchaseRequisition/showPR.html", context)

@require_http_methods(["POST"])
def saveIdExpressPR(request):
    try:
        list_id = request.POST.getlist('id') or None
        if list_id:
            list_id = list(map(int, list_id))
            list_product = request.POST.getlist('product') or None
            try:
                list_product = list(map(int, list_product))
            except ValueError:
                pass
            for i, val_id in enumerate(list_id):
                for j, val_product in enumerate(list_product):
                    if i == j:
                        item = get_object_or_404(RequisitionItem, id=val_id)
                        if val_product != "":
                            try:
                                product_item = get_object_or_404(Product, id=val_product)
                                item.product = product_item
                            except:
                                return False
                            item.save()
                    else:
                        pass
    except stripe.error.CardError as e:
        return False, e


@login_required(login_url='signIn')
def viewPRApprove(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    data = PurchaseRequisition.objects.filter(Q(purchase_status_id = 1)| Q(approver_status_id = 1) & ~Q(purchase_status_id = 3), is_draft = False, branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = PurchaseRequisitionFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
                'prs':dataPage,
                'filter':myFilter,
                'ap_pr_page': "tab-active",
                'ap_pr_show': "show",
                active :"active show",
                "colorNav":"enableNav"
              }

    return render(request,'purchaseRequisitionApprove/viewPRApprove.html',context)

#ไม่อนุมัติต้องกรอกเหตุผล: คืนเหตุผล, None ถ้าไม่ใช่การไม่อนุมัติ, False ถ้าไม่ได้กรอก (แจ้ง error แล้ว)
def get_reject_reason(request, status):
    if status.id != 3:
        return None
    reject_reason = (request.POST.get('reject_reason') or '').strip()
    if not reject_reason:
        messages.error(request, 'กรุณากรอกเหตุผลการไม่อนุมัติ')
        return False
    return reject_reason

#ใบขอซื้อถัดไปที่รออนุมัติของ user (เงื่อนไขเดียวกับหน้า home)
def next_pr_approve(request, permiss_pr, exclude_id):
    if not permiss_pr:
        return None
    return PurchaseRequisition.objects.filter(purchase_status = 2, approver_status = 1, is_draft = False, approver_user = request.user, branch_company__code__in = permiss_pr).exclude(id = exclude_id).first()

def editPRApprove(request, pr_id, isFromHome):
    active = request.session.get('company_code', 'ALL')

    try:
        company_in = findCompanyIn(request)
    except:
        company_in = BaseBranchCompany.objects.filter(code = active).values('code')

    pr = PurchaseRequisition.objects.get(id=pr_id)
    bc = BaseBranchCompany.objects.get(code = pr.branch_company)

    items= RequisitionItem.objects.filter(requisition_id = pr.requisition.id, quantity_pr__gt=0)
    requisition = Requisition.objects.get(id=pr.requisition.id)
    baseUrgency = BaseUrgency.objects.all()
    baseUnit = BaseUnit.objects.all()

    #หาจำนวนสินค้าทั้งหมด
    quantityTotal = 0
    for item in items:
        quantityTotal += item.quantity_pr

    #get permission with position login
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)

        permiss = BasePermission.objects.filter(codename ='CAAPR')
        permiss_pr = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename='CAAPR', branch_company__code__in = company_in).values('branch_company__code')
    except:
        permiss_pr  = None

    try:
        in_company = BaseBranchCompany.objects.filter(userprofile = user_profile, code__in = permiss_pr).exists()
    except:
        pass


    #ถ้าเป็นผู้อนุมัติ
    isPermiss = False
    if(permiss_pr and in_company):
        try:
            #ดึงข้อมูล PurchaseRequisition
            isPermiss = PurchaseRequisition.objects.filter(id = pr_id, approver_user = request.user, is_draft = False, branch_company__code__in = permiss_pr).exists() #หาสถานะรอดำเนินการของผู้อนุมัติ
            #หาความยาวของ index PurchaseRequisition ที่มี สถานะรอดำเนินการของผู้อนุมัติ
        except PurchaseRequisition.DoesNotExist:
            isPermiss = False

    #อนุมัติแล้ว แสดงปุ่มรายการถัดไปแทนปุ่มปริ้น
    next_pr = None
    if request.user.is_authenticated and pr.approver_user_id == request.user.id and pr.approver_status_id != 1:
        next_pr = next_pr_approve(request, permiss_pr, pr.id)

    context = {
        'items':items,
        'requisition':requisition,
        'quantityTotal': quantityTotal,
        'baseUrgency': baseUrgency,
        'baseUnit': baseUnit,
        'pr':pr,
        'isPermiss':isPermiss,
        'isFromHome':isFromHome,
        'next_pr':next_pr,
        'bc':bc,
        'ap_pr_page': "tab-active",
        'ap_pr_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }

    if request.method == 'POST':
        post_status = request.POST['status'] or None
        status = BaseApproveStatus.objects.get(name = post_status)

        reject_reason = get_reject_reason(request, status)
        if reject_reason is False:
            return redirect('editPRApprove', pr_id = pr_id, isFromHome = isFromHome)

        obj = PurchaseRequisition.objects.get(id = pr_id)
        #ผู้ขอซื้อ
        if(obj.purchase_user_id == request.user.id):
            obj.purchase_status = status
            obj.purchase_update = datetime.datetime.now()
            if reject_reason:
                obj.reject_reason = reject_reason
        #ผู้อนุมัติ
        if(isPermiss):
            obj.approver_status = status
            obj.approver_user_id = request.user.id
            obj.approver_update = datetime.datetime.now()
            if reject_reason:
                obj.reject_reason = reject_reason
        #หากอนุมัติแล้วแก้ใบขอเบิกไม่ได้
        if obj.purchase_status_id != 1 or obj.approver_status_id != 1:
            try:
                r = Requisition.objects.get(purchase_requisition_id = obj.id)
                r.is_edit = False
                r.save()
            except Requisition.DoesNotExist: #ยกเลิกเนื่องจาก ออกใบขอซื้อเบิล 22/10/2024
                obj.approver_status_id = 4
                tmp_note = obj.note
                obj.note = "(ยกเลิกจากระบบ)" + tmp_note
        obj.save()
        return redirect('editPRApprove', pr_id = pr_id, isFromHome = isFromHome)

    return render(request, "purchaseRequisitionApprove/editPRApprove.html", context)


#รายการสินค้าในหน้ารายการใบเปรียบเทียบราคา / ใบสั่งซื้อ (แสดง 3 รายการแรก + และอีก N รายการ)
def _doc_item_rows(qs):
    rows = []
    for it in qs:
        ri = it.item
        name = ''
        if ri:
            name = ri.product_name or (str(ri.product) if ri.product_id else '')
        rows.append({'code': ri.product_id if ri else '', 'name': name, 'quantity': it.quantity, 'unit': it.unit.name if it.unit_id else ''})
    return rows

def attach_po_item_list(pos):
    ids = [po.id for po in pos]
    items = PurchaseOrderItem.objects.filter(po_id__in=ids).select_related('item__product', 'unit').order_by('id')
    by_po = {}
    for it in items:
        by_po.setdefault(it.po_id, []).append(it)
    for po in pos:
        po.item_list = _doc_item_rows(by_po.get(po.id, []))

def attach_cp_item_list(cps):
    #รายการของร้านที่เลือก ถ้ายังไม่เลือกใช้ร้านแรก (ทุกร้านเสนอรายการเดียวกัน)
    ids = [cp.id for cp in cps]
    items = ComparisonPriceItem.objects.filter(bidder__cp_id__in=ids).select_related('item__product', 'unit', 'bidder').order_by('bidder_id', 'id')
    by_cp = {}
    for it in items:
        by_cp.setdefault(it.bidder.cp_id, {}).setdefault(it.bidder_id, {'select': it.bidder.is_select, 'items': []})['items'].append(it)
    for cp in cps:
        bidders = by_cp.get(cp.id, {})
        chosen = next((b for b in bidders.values() if b['select']), None) or next(iter(bidders.values()), None)
        cp.item_list = _doc_item_rows(chosen['items'] if chosen else [])

@login_required(login_url='signIn')
def viewPO(request):
    active = request.session.get('company_code', 'ALL')
    data = PurchaseOrder.objects.filter(Q(approver_status_id = 1) | Q(is_receive = False) & ~Q(approver_status_id = 3), is_cancel = False, branch_company__code = active)

    rejected = PurchaseOrder.objects.filter(approver_status_id = 3, is_cancel = False, branch_company__code = active)

    #กรองข้อมูล
    myFilter = PurchaseOrderFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter, rejected)
    if suggest:
        return suggest
    data = myFilter.qs
    rejected = PurchaseOrderFilter(request.GET, queryset = rejected).qs

    #แท็ป กำลังดำเนินการ (ไม่ใช่แบบร่าง) / แบบร่าง / ไม่อนุมัติ
    data, tab_context = split_draft_tab(request, data, rejected)

    #สร้าง page (?focus=<id> หลังบันทึก: เปิดหน้าที่มีใบนั้นอยู่ แล้วเลื่อนไปที่แถว)
    p = Paginator(data, 10)
    page, focus_id = focus_page(request, data, p)
    dataPage = p.get_page(page)

    #แท็ปไม่อนุมัติ: ปุ่มขอเปลี่ยนแปลงรายละเอียดรายการ (สิทธิเดียวกับหน้า showPO)
    if tab_context['tab'] == 'reject':
        for po in dataPage:
            po.can_re_approve = can_request_po_re_approve(request.user, po)
    attach_po_item_list(dataPage)
    attach_po_over_amount_max(dataPage)

    prs = PurchaseOrderItem.objects.filter(po__in=data).values('item__requisit__pr_ref_no','item__requisit__purchase_requisition_id','po')

    context = {
        'pos':dataPage,
        'focus_id':focus_id,
        'filter':myFilter,
        'prs': prs,
        'po_page': "tab-active",
        'po_show': "show",
        active :"active show",
        "colorNav":"enableNav",
        **tab_context,
    }
    return render(request, "purchaseOrder/viewPO.html", context)

def preparePO(request):
    return render(request, 'purchaseOrder/preparePO.html')

def createPO(request):
    try:
        company = BaseBranchCompany.objects.get(code = request.session.get('company_code', 'ALL'))
    except:
        return redirect('signOut')

    # set ค่าเริ่มต้นของเจ้าหน้าที่พัสดุ และสเตตัสการอนุมัติเป็น รอดำเนินการ
    form = PurchaseOrderForm(request.POST or None)
    if form.is_valid():
        form = PurchaseOrderForm(request.POST or None, request.FILES)
        new_contact = form.save(commit=False)
        new_contact.stockman_user = request.user
        new_contact.approver_status_id = 1
        new_contact.branch_company = company
        new_contact.save()
        return HttpResponseRedirect(reverse('createPOItem', args=(new_contact.pk,)))

    context = {
        'form':form,
        #ใบสั่งซื้อที่สร้างตรงนี้ออกจากใบขอซื้อ (PR) จัดซื้อจึงเลือกผู้อนุมัติได้
        'isEditApproverUserPO': can_edit_approver_user_po(request.user, False),
        'po_page': "tab-active",
        'po_show': "show",
    }

    return render(request, "purchaseOrder/createPO.html", context)

def editPO(request, po_id):
    po = PurchaseOrder.objects.get(id=po_id)
    form = PurchaseOrderForm(instance=po)
    if request.method == 'POST':
        form = PurchaseOrderForm(request.POST, request.FILES, instance=po) #ต้องส่ง request.FILES ด้วย ไม่งั้นไฟล์ใบเสนอราคาที่เลือกใหม่จะไม่ถูกบันทึก
        if form.is_valid():
            doc_saved_message(request, form.save())
            return redirect('viewPO')

    context = {
        'form':form,
        'isEditApproverUserPO': can_edit_approver_user_po(request.user, po.cp_id is not None),
        'po_page': "tab-active",
        'po_show': "show",
    }

    return render(request, "purchaseOrder/createPO.html", context)

@login_required(login_url='signIn')
def editPOFromPR(request, po_id):
    #รวมเข้ากับหน้า editPOItem แล้ว (ข้อมูลผู้จำหน่าย ประเมินร้านค้า และรายการสินค้าอยู่หน้าเดียวกัน)
    #คง URL ไว้ให้ลิงก์เดิมใช้ได้ สิทธิเดียวกับ editPOItem: ผู้จัดทำหรือ superuser และเฉพาะใบที่รออนุมัติ
    po = get_object_or_404(PurchaseOrder, id=po_id)
    forbidden = po_edit_forbidden(request.user, po)
    if forbidden:
        return forbidden
    return redirect('editPOItem', po_id = po_id, isFromPR = 'True', isReApprove = 'False')

def editPOFromComparison(request, po_id):
    po = PurchaseOrder.objects.get(id=po_id)
    form = PurchaseOrderFromComparisonPriceForm(instance=po)
    if request.method == 'POST':
        form = PurchaseOrderFromComparisonPriceForm(request.POST, instance=po)
        if form.is_valid():
            doc_saved_message(request, form.save())
            return redirect('viewPO')

    context = {
        'form':form,
        'po_page': "tab-active",
        'po_show': "show",
    }

    return render(request, "purchaseOrder/createPO.html", context)

def removePO(request, po_id):
    po = PurchaseOrder.objects.get(id = po_id)
    #ลบ item ใน PurchaseOrder ด้วย
    items = PurchaseOrderItem.objects.filter(po = po)
    for obj in items:
        try:
            d_item = RequisitionItem.objects.get(id = obj.item.id)
            #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
            po_sum_quantity = calculateSumQuantityPOItem(obj.item, po)
            sum_po_cp = calculateSumQuantityCPAndPOItem(obj.item)
            remain = d_item.quantity_pr - (sum_po_cp - po_sum_quantity)

            #save จำนวนสินค้าที่ใช้ไปแล้ว
            d_item.quantity_used = sum_po_cp - po_sum_quantity

            if remain <= 0:
                d_item.is_used = True
                d_item.save()
                #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                check_item = RequisitionItem.objects.filter(requisit = d_item.requisit, is_used = False).distinct()
                if check_item:
                    try:
                        pr = PurchaseRequisition.objects.get(requisition = d_item.requisit)
                        pr.is_complete = True
                        pr.save()
                    except:
                        pass
            else:
                d_item.is_used = False
                d_item.save()
                pr = PurchaseRequisition.objects.get(requisition = d_item.requisit)
                pr.is_complete = False
                pr.save()
        except RequisitionItem.DoesNotExist:
            pass

    items.delete()

    #ล้าง po_ref_no ที่ผูกไว้
    try:
        cp = ComparisonPrice.objects.get(po_ref_no = po.ref_no)
        cp.po_ref_no = ""
        cp.save()
    except (ComparisonPrice.DoesNotExist, AttributeError):
        pass

    #ลบรายการประเมินร้านค้าที่ผูกไว้
    try:
        rd = RateDistributor.objects.filter(po = po)
        for r in rd:
            r.delete()
    except (RateDistributor.DoesNotExist, AttributeError):
        pass

    #ลบ PurchaseOrder ทีหลัง
    po.delete()
    return redirect('viewPO')

#หน้าแก้ไขใบสั่งซื้อ (editPOItem) และหน้าอนุมัติ (editPOApprove) โหลดหน้านี้ใน iframe เพื่อปริ้น อนุญาตเฉพาะเว็บเดียวกัน
@xframe_options_sameorigin
def showPO(request, po_id, mode):
    active = request.session.get('company_code', 'ALL')

    base_po_type = BasePOType.objects.all()
    po = PurchaseOrder.objects.get(id = po_id)
    bc = BaseBranchCompany.objects.get(code = po.branch_company)

    items = PurchaseOrderItem.objects.filter(po = po)

    new_pr_id = dict()
    if items:
        for obj in items:
            if obj.item.requisit.purchase_requisition_id not in new_pr_id:
                new_pr_id[obj.item.requisit.purchase_requisition_id] = obj

    new_pr = dict()
    for id in new_pr_id:
        try:
            pr = PurchaseRequisition.objects.get(id = id)
            new_pr[pr] = pr
        except PurchaseRequisition.DoesNotExist:
            pass
    
    page = POPageMode(mode)
    show = POShowMode(mode)

    form = PurchaseOrderReceiptForm(instance=po)
    if request.method == 'POST' and 'btnformPOr' in request.POST:
        form = PurchaseOrderReceiptForm(request.POST, request.FILES, instance=po)
        if form.is_valid():
            form.save()
            return redirect('viewPOHistory')

    poa_form = PurchaseOrderAddressCompanyForm(instance=po)
    if request.method == 'POST' and 'btnformPOa' in request.POST:
        poa_form = PurchaseOrderAddressCompanyForm(request.POST, request.FILES, instance=po)
        if poa_form.is_valid():
            poa_form.save()
            return redirect('showPO', po_id = po_id , mode = mode)

    cancel_form = PurchaseOrderCancelForm(instance=po)
    if request.method == 'POST' and 'btnformCancelPO' in request.POST:
        if not can_cancel_po(request.user, po):
            return HttpResponseForbidden('ไม่มีสิทธิขอยกเลิกใบสั่งซื้อ/ใบสั่งจ้างนี้')
        cancel_form = PurchaseOrderCancelForm(request.POST, instance=po)
        if cancel_form.is_valid():
            cc = cancel_form.save(commit=False)
            if cc.cancel_reason is not None:
                cc.is_cancel = True
                cc.save()
                rePOItemIsUse(po_id)#หากยกเลิกรายการ เช็ค item และนำใบขอซื้อกลับมาทำใหม่
            return redirect('showPO', po_id = po_id , mode = mode)

    #ถ้า user login เป็นจัดซื้อ
    isPurchasing = is_purchasing(request.user)
    #ถ้า user login เป็นจัดซื้อ
    isSupplies = is_supplies(request.user)
    isUploadeReceipt = False
    if isPurchasing or isSupplies:
        isUploadeReceipt = True

    context = {
            'po':po,
            'items':items,
            'new_pr':new_pr,
            'form': form,
            'isUploadeReceipt':isUploadeReceipt,
            'isPurchasing':isPurchasing,
            'canRequestReApprove':can_request_po_re_approve(request.user, po),
            'canCancel':can_cancel_po(request.user, po),
            'mode': mode,
            'poa_form':poa_form,
            'cancel_form':cancel_form,
            'bc':bc,
            'base_po_type':base_po_type,
            page: "tab-active",
            show: "show",
            active :"active show",
			"disableTab":"disableTab",
			"colorNav":"disableNav"
    }
    return render(request, 'purchaseOrder/showPO.html',context)

def rePOItemIsUse(po_id):
    items = PurchaseOrderItem.objects.filter(po = po_id)
    for obj in items:
        try:
            d_item = RequisitionItem.objects.get(id = obj.item.id)
            #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
            po_sum_quantity = calculateSumQuantityPOItem(obj.item, po_id)
            sum_po_cp = calculateSumQuantityCPAndPOItem(obj.item)
            remain = d_item.quantity_pr - (sum_po_cp - po_sum_quantity)

            #save จำนวนสินค้าที่ใช้ไปแล้ว
            d_item.quantity_used = sum_po_cp - po_sum_quantity

            if remain <= 0:
                d_item.is_used = True
                d_item.save()
                #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                check_item = RequisitionItem.objects.filter(requisit = d_item.requisit, is_used = False).distinct()
                if check_item:
                    try:
                        pr = PurchaseRequisition.objects.get(requisition = d_item.requisit)
                        pr.is_complete = True
                        pr.save()
                    except:
                        pass
            else:
                d_item.is_used = False
                d_item.save()
                pr = PurchaseRequisition.objects.get(requisition = d_item.requisit)
                pr.is_complete = False
                pr.save()
        except RequisitionItem.DoesNotExist:
            pass

def relax_required_for_draft(form):
    """บันทึกแบบร่าง: ไม่บังคับกรอกช่องที่ในฐานข้อมูลเว้นว่างได้ (null=True)"""
    for name, field in form.fields.items():
        try:
            if form._meta.model._meta.get_field(name).null:
                field.required = False
        except FieldDoesNotExist:
            pass

def require_approver_user_po(form):
    """ผู้ที่เลือกผู้อนุมัติได้ (can_edit_approver_user_po) ต้องเลือกผู้อนุมัติใบสั่งซื้อก่อนส่ง
    บันทึกแบบร่างยังเว้นว่างได้ (relax_required_for_draft)"""
    if 'approver_user' in form.fields:
        form.fields['approver_user'].required = True

def collect_form_errors(forms, formset = None):
    """รวมข้อความ error ของฟอร์ม/formset เป็น list "ชื่อช่อง: ข้อความ" สำหรับแจ้งเตือนผู้ใช้"""
    errors = []
    for f in forms:
        for name, errs in f.errors.items():
            label = f.fields[name].label if name in f.fields and f.fields[name].label else name
            for e in errs:
                errors.append(e if name == '__all__' else '%s: %s' % (label, e))
    if formset is not None:
        errors += list(formset.non_form_errors())
        for i, e in enumerate(formset.errors):
            for name, errs in e.items():
                label = formset.forms[i].fields[name].label if name in formset.forms[i].fields else name
                for msg in errs:
                    errors.append('รายการที่ %d %s: %s' % (i + 1, label, msg))
    return errors

def is_save_draft(request):
    """กดปุ่มบันทึกแบบร่าง (ส่งค่าผ่าน hidden input เพราะปุ่ม submit ถูก disable ตอนกดบันทึก)"""
    return request.POST.get('save_draft') == '1'

def po_amount_max_without_cp(po):
    """วงเงินสูงสุด (ap_amount_max ของสิทธิ CAAPO) ที่ออกใบสั่งซื้อได้โดยไม่ต้องมีใบเปรียบเทียบราคา
    คืนเป็นสตริงตัวเลข (เช่น '5000.00') ให้หน้า JS เทียบกับจำนวนเงินรวมทั้งสิ้นตอนกดบันทึกและส่งอนุมัติ
    คืน None (ไม่เช็ค) ถ้าใบสั่งซื้อออกจากใบเปรียบเทียบราคาแล้ว หรือยังไม่ได้ตั้งวงเงินไว้"""
    if po is None or po.cp_id is not None:
        return None
    amount_max = BasePermission.objects.filter(codename = 'CAAPO').values_list('ap_amount_max', flat = True).first()
    return str(amount_max) if amount_max is not None else None

def po_amount_over_max_message(amount_max):
    #ข้อความเดียวกับ alert ฝั่ง JS (_po_amount_max_check_js.html) วงเงินเต็มจำนวนแสดงไม่มีทศนิยม (5,000)
    max_text = '{:,.2f}'.format(Decimal(amount_max))
    if max_text.endswith('.00'):
        max_text = max_text[:-3]
    return 'ไม่สามารถบันทึกและส่งอนุมัติได้ เนื่องจากยอดเงินตั้งแต่ {} บาทขึ้นไปต้องมีใบเปรียบเทียบราคา กรุณาออกใบเปรียบเทียบราคาก่อนออกใบสั่งซื้อ/ใบสั่งจ้าง'.format(max_text)

def attach_po_over_amount_max(pos):
    """หน้ารายการใบสั่งซื้อ: ตั้ง po.over_amount_max = วงเงิน CAAPO (Decimal) ให้ใบที่ยังรออนุมัติ
    ไม่ได้ออกจากใบเปรียบเทียบราคา และจำนวนเงินรวมทั้งสิ้นตั้งแต่วงเงินขึ้นไป (ต้องออกใบเปรียบเทียบราคาก่อน)
    ใบอื่นตั้งเป็น None"""
    amount_max = BasePermission.objects.filter(codename = 'CAAPO').values_list('ap_amount_max', flat = True).first()
    for po in pos:
        po.over_amount_max = None
        if (amount_max is not None and po.cp_id is None and po.approver_status_id == 1
                and po.amount is not None and po.amount >= amount_max):
            po.over_amount_max = amount_max

def check_po_amount_over_max(price_form, po):
    """บันทึกและส่งอนุมัติ: จำนวนเงินรวมทั้งสิ้นตั้งแต่วงเงิน CAAPO ขึ้นไปห้ามบันทึก (ต้องออกใบเปรียบเทียบราคาก่อน)
    เรียกหลัง price_form.is_valid() แล้ว ถ้าถึงวงเงินจะใส่ error ที่ช่อง amount และคืน False"""
    amount_max = po_amount_max_without_cp(po)
    amount = price_form.cleaned_data.get('amount')
    if amount_max is None or amount is None or amount < Decimal(amount_max):
        return True
    price_form.add_error('amount', po_amount_over_max_message(amount_max))
    return False

PO_AMOUNT_NOT_POSITIVE_MESSAGE = 'ไม่สามารถบันทึกและส่งอนุมัติได้ เนื่องจากจำนวนเงินรวมทั้งสิ้นต้องมากกว่า 0 บาท'

def check_po_amount_positive(price_form, amount = None):
    """บันทึกและส่งอนุมัติ: จำนวนเงินรวมทั้งสิ้นต้องมากกว่า 0 (ใบที่ยอด 0 ไม่ขึ้นในรายการรออนุมัติของผู้อนุมัติ)
    เรียกหลัง price_form.is_valid() แล้ว amount = ยอดที่จะบันทึกจริง (ใบที่ล็อกราคาจากใบเปรียบเทียบ)
    ถ้าไม่ส่งมาใช้ค่าในฟอร์ม ไม่ผ่านจะใส่ error ที่ช่อง amount และคืน False"""
    if amount is None:
        amount = price_form.cleaned_data.get('amount')
    if amount is not None and amount > 0:
        return True
    price_form.add_error('amount', PO_AMOUNT_NOT_POSITIVE_MESSAGE)
    return False

def createPOItem(request, po_id):
    template_name = 'purchaseOrderItem/createPOItem.html'
    heading_message = 'Model Formset Demo'

    active = request.session.get('company_code', 'ALL')
    bc = BaseBranchCompany.objects.get(code = active)

    #ดึง item ที่ทำใบ po แล้ว
    itemList = RequisitionItem.objects.filter(requisit__purchase_requisition_id__isnull = False, is_receive = False, product__isnull = False)

    po_data = PurchaseOrder.objects.get(id=po_id)
    if request.method == 'GET':
        formset = PurchaseOrderItemModelFormset(queryset=PurchaseOrderItem.objects.none())
        price_form = PurchaseOrderPriceForm()
    elif request.method == 'POST':
        formset = PurchaseOrderItemModelFormset(request.POST)
        price_form = PurchaseOrderPriceForm(request.POST, instance=po_data)
        price_ok = price_form.is_valid()
        if price_ok and not is_save_draft(request):
            price_ok = check_po_amount_positive(price_form) and check_po_amount_over_max(price_form, po_data)
        if formset.is_valid() and price_ok:
            # Check if PO items already exist for this PO to prevent duplicate creation
            if PurchaseOrderItem.objects.filter(po=po_data).exists():
                return redirect('viewPO')

            # save ราคาใบ po
            price = price_form.save(commit=False)
            if not price.discount:
                price.discount = 0.00
            if not price.freight:
                price.freight = 0.00
            #บันทึกแบบร่าง ยังไม่ส่งไปหาผู้อนุมัติ
            price.is_draft = is_save_draft(request)
            price.save()

            # save po item
            for form in formset:
                # only save if name is present
                if form.cleaned_data.get('item'):
                    obj = form.save(commit=False)
                    obj.po = po_data
                    obj.save()
            #redirect นอก loop: กลับหน้ารายการ เลื่อนไปที่แถวของใบนี้ พร้อมแจ้งผลการบันทึก
            return redirect_list_focus('viewPO', price, request)
        if price_form.has_error('amount'):
            messages.error(request, '; '.join(price_form.errors['amount']))

    po = PurchaseOrder.objects.get(id = po_id)
    context = {
        'po':po,
        'po_page': "tab-active",
        'po_show': "show",
        'bc':bc,
        'formset': formset,
        'price_form': price_form,
        'itemList':itemList,
        'poAmountMax': po_amount_max_without_cp(po),
        'heading': heading_message,
    }
    return render(request, template_name, context)

def formset_has_item_outside(formset, allowed_item_ids):
    """มีแถวใน formset ที่ใช้สินค้า (RequisitionItem) นอกเหนือจากที่อยู่ในเอกสารหรือไม่
    หน้าแก้ไขให้เลือกสินค้าได้เฉพาะรายการในเอกสาร (itemList) ค่าอื่นมาจากการแก้ POST เอง
    ตรวจแถวที่ติ๊กลบด้วย เพราะตอนลบ view คำนวณจำนวนที่ใช้ไปใหม่จาก obj.item ซึ่งเป็นค่าที่ส่งมา
    และแถวเดิมที่ติ๊กลบต้องเป็นสินค้าเดิมที่บันทึกไว้"""
    for form in formset.forms:
        cleaned = getattr(form, 'cleaned_data', None) or {}
        item = cleaned.get('item')
        if item is None:
            continue
        if item.id not in allowed_item_ids:
            return True
        if cleaned.get('DELETE') and form.instance.pk and item.id != form.initial.get('item'):
            return True
    return False

def item_outside_response():
    return HttpResponseBadRequest('รายการสินค้าไม่อยู่ในเอกสารนี้')

def cp_item_ids(cp_id):
    """สินค้า (RequisitionItem) ที่อยู่ในใบเปรียบเทียบราคา (ทุกร้านค้า)"""
    return set(ComparisonPriceItem.objects.filter(cp = cp_id).values_list('item_id', flat = True))

def is_po_owner(user, po):
    """ผู้จัดทำใบสั่งซื้อ (stockman_user) หรือ superuser"""
    return user.is_superuser or (po.stockman_user_id is not None and po.stockman_user_id == user.id)

def can_request_po_re_approve(user, po):
    """ขอเปลี่ยนแปลงรายละเอียดใบสั่งซื้อได้: superuser หรือจัดซื้อที่เป็นผู้จัดทำและอยู่บริษัทของใบสั่งซื้อ"""
    return user.is_superuser or (
        is_purchasing(user) and is_po_owner(user, po) and user_in_branch_company(user, po.branch_company))

def can_cancel_po(user, po):
    """ขอยกเลิกรายการใบสั่งซื้อได้: ผู้จัดทำ (stockman_user) หรือ superuser
    เฉพาะใบที่ยังไม่ยกเลิก และผ่านการอนุมัติแล้ว หรืออยู่ในฉบับแก้ไข (เหมือนเงื่อนไขแสดงปุ่ม)"""
    return is_po_owner(user, po) and not po.is_cancel and (po.approver_status_id != 1 or po.is_re_approve)

def po_edit_forbidden(user, po):
    """หน้าแก้ไขใบสั่งซื้อ (editPOItem) คืน HttpResponseForbidden ถ้าแก้ไม่ได้ ไม่งั้นคืน None
    - แก้ได้เฉพาะผู้จัดทำ (stockman_user) หรือ superuser
    - แก้ได้เฉพาะใบที่รออนุมัติ ใบที่ยกเลิกแล้วต้องขอเปลี่ยนแปลงรายละเอียดรายการ (requestPOReApprove) ก่อน
      ใบที่อนุมัติ/ไม่อนุมัติแล้วก็เช่นกัน (รวมถึง superuser)"""
    if not is_po_owner(user, po):
        return HttpResponseForbidden('ไม่มีสิทธิแก้ไขใบสั่งซื้อ/ใบสั่งจ้างนี้')
    if po.approver_status_id != 1 or (po.is_cancel and not po.is_re_approve):
        return HttpResponseForbidden('แก้ไขได้เฉพาะใบสั่งซื้อ/ใบสั่งจ้างที่รออนุมัติ กรุณาขอเปลี่ยนแปลงรายละเอียดรายการก่อน')
    return None

@login_required(login_url='signIn')
@require_http_methods(["POST"])
def requestPOReApprove(request, po_id):
    """ขอเปลี่ยนแปลงรายละเอียดรายการใบสั่งซื้อ (ฉบับแก้ไข)
    ใบที่อนุมัติ/ไม่อนุมัติ/ยกเลิกแล้ว กลับเป็นรอดำเนินการ และเป็นแบบร่างก่อน
    ผู้อนุมัติจะอนุมัติได้หลังกด "บันทึกและส่งอนุมัติ" ในหน้าแก้ไข
    ใบที่ยกเลิกแล้ว จะกลับเป็นรายการปกติตอนบันทึกในหน้าแก้ไข
    รับเฉพาะ POST (มี CSRF) และเฉพาะ can_request_po_re_approve"""
    po = get_object_or_404(PurchaseOrder, id = po_id)
    if not can_request_po_re_approve(request.user, po):
        return HttpResponseForbidden('ไม่มีสิทธิขอเปลี่ยนแปลงรายละเอียดใบสั่งซื้อ/ใบสั่งจ้างนี้')

    mark_po_re_approve(po)
    return redirect('editPOItem', po_id = po.id, isFromPR = 'False', isReApprove = 'True')

def mark_po_re_approve(po):
    """ตั้งใบสั่งซื้อเป็นฉบับแก้ไข (ไม่เช็คสิทธิ ผู้เรียกเช็ค can_request_po_re_approve เอง) แล้ว save
    ใบที่ส่งขออนุมัติใหม่ไปแล้ว (รอดำเนินการ) จะไม่ถูกดึงกลับเป็นแบบร่าง คืน True ถ้ามีการเปลี่ยน"""
    if po.approver_status_id == 1 and not po.is_cancel:
        return False
    #จำเวลาที่ใบสั่งซื้อถูกอนุมัติครั้งล่าสุดก่อนล้าง ใช้ตัดสินว่าใบเปรียบเทียบอนุมัติหลังจากนั้นหรือไม่
    #ใบที่ถูกปฏิเสธ (ไม่อนุมัติ) ไม่จำ: ใช้เวลาที่ขอเปลี่ยนแปลงแทน กันการเลี่ยงคำปฏิเสธของผู้อนุมัติใบสั่งซื้อ
    #ใบที่ยกเลิกแล้วก็ไม่จำ (เปิดใช้ใหม่ต้องให้ผู้อนุมัติใบสั่งซื้ออนุมัติ)
    po.re_approve_prev_decision_at = (po.approver_update or timezone.now()) if po.approver_status_id == 2 and not po.is_cancel else None
    po.approver_status_id = 1
    po.approver_update = None
    po.reject_reason = None
    po.re_approve_requested_at = timezone.now()
    po.auto_approved_by_cp = False
    po.is_re_approve = True
    po.is_draft = True
    po.save()
    return True

def pull_cp_into_po(po, cp):
    """ดึงข้อมูลร้านที่เลือกในใบเปรียบเทียบมาแทนที่ในใบสั่งซื้อ (ราคา รายการ ผู้จำหน่าย เครดิต ภาษี ใบเสนอราคา ที่อยู่ ผู้อนุมัติ)
    ผู้เรียกต้องอยู่ใน transaction.atomic() และล็อกแถวใบสั่งซื้อแล้ว คืนข้อความเหตุผลถ้าดึงไม่ได้ (ไม่เปลี่ยนอะไร) ไม่งั้นคืน None
    ดึงแล้วใบกลับเป็นแบบร่าง ล้างสถานะรอใบเปรียบเทียบ (ต้องส่งอนุมัติใหม่)"""
    #ลบรายการใบสั่งซื้อแล้วสร้างใหม่ ข้อมูลรับของจะหาย ใบที่รับของแล้วจึงดึงข้อมูลทับไม่ได้
    if po_has_receipt(po):
        return 'ใบสั่งซื้อ ' + str(po.ref_no) + ' มีการรับสินค้าแล้ว'
    cpd = selected_cpd(cp)
    if cpd is None:
        return 'ใบเปรียบเทียบราคา ' + str(cp.ref_no) + ' ยังไม่ได้เลือกผู้จำหน่าย'

    po.distributor = cp.select_bidder
    po.credit = cpd.credit
    po.vat_type = cpd.vat_type
    po.quotation_pdf = cpd.quotation_pdf
    po.address_company = cp.address_company
    #ผู้อนุมัติตามใบเปรียบเทียบ (ถ้ายังไม่มี เช่นผู้อนุมัติพิเศษยังไม่ถูกกำหนด คงผู้อนุมัติเดิมไว้)
    final_approver = cp_final_approver(cp)
    if final_approver is not None:
        #ผู้อนุมัติเปลี่ยนเป็นผู้อนุมัติของใบเปรียบเทียบได้ ไม่ล้างการอนุมัติครั้งก่อน: ใบสั่งซื้อที่ตรงกับใบเปรียบเทียบ
        #ยึดการอนุมัติของใบเปรียบเทียบ (ร้านค้า ราคา รายการ ผู้อนุมัติ ผ่านการอนุมัติของใบเปรียบเทียบแล้ว) ผู้ใช้ตัดสินใจ 2026-12-02
        po.approver_user = final_approver
    po.is_wait_cp = False
    po.auto_approved_by_cp = False
    #ข้อมูลเปลี่ยนโดยไม่ผ่านการตรวจตอนส่งอนุมัติ จึงกลับเป็นแบบร่างเสมอ (ออกจากคิวผู้อนุมัติ) ต้องกดบันทึกและส่งอนุมัติใหม่
    po.is_draft = True
    #ลบรายการเดิมก่อน เพราะ copy_cp_price_and_items_to_po สร้างรายการเพิ่ม (และ save ใบสั่งซื้อให้)
    PurchaseOrderItem.objects.filter(po = po).delete()
    copy_cp_price_and_items_to_po(po, cp)
    return None

def cp_linked_active_pos(cp):
    """ใบสั่งซื้อที่ผูกกับใบเปรียบเทียบนี้และยังไม่ยกเลิก"""
    return PurchaseOrder.objects.filter(cp = cp, is_cancel = False).order_by('id')

def po_follow_cp_skip_reason(user, po):
    """เหตุผลที่ปุ่ม "บันทึกและส่งอนุมัติพร้อมแก้ใบสั่งซื้อ" ข้ามใบสั่งซื้อนี้ (None = แก้ได้)"""
    if not can_request_po_re_approve(user, po):
        return 'ไม่มีสิทธิขอเปลี่ยนแปลงใบสั่งซื้อนี้ (ต้องเป็นผู้จัดทำใบสั่งซื้อในกลุ่มจัดซื้อ)'
    if po_has_receipt(po):
        return 'รับสินค้าแล้ว'
    return None

def revise_pos_follow_cp(user, cp):
    """ใบเปรียบเทียบฉบับแก้ไขกด "บันทึกและส่งอนุมัติพร้อมแก้ใบสั่งซื้อ": ทุกใบสั่งซื้อที่ผูกอยู่ (ยังไม่ยกเลิก)
    ขอเปลี่ยนแปลงรายละเอียด -> ดึงข้อมูลจากใบเปรียบเทียบ ใบสั่งซื้อเป็นแบบร่าง (ยังไม่ส่งอนุมัติ)
    ผู้ใช้ไปตรวจ/แก้ในหน้าแก้ไขใบสั่งซื้อแล้วกดบันทึกและส่งอนุมัติเอง (รอ/อนุมัติตามใบเปรียบเทียบใน editPOItem)
    ใบที่ไม่มีสิทธิ/รับของแล้วข้าม
    ผู้เรียกต้องอยู่ใน transaction.atomic() หลังบันทึกใบเปรียบเทียบแล้ว ล็อกใบเปรียบเทียบก่อนใบสั่งซื้อ (ลำดับ CP -> PO)
    คืน (done [PurchaseOrder], skipped [(ref_no, reason)])"""
    cp = ComparisonPrice.objects.select_for_update().get(id = cp.id)
    done, skipped = [], []
    for po in PurchaseOrder.objects.select_for_update().filter(cp = cp, is_cancel = False).order_by('id'):
        reason = po_follow_cp_skip_reason(user, po)
        if reason is None and selected_cpd(cp) is None:
            reason = 'ใบเปรียบเทียบยังไม่ได้เลือกผู้จำหน่าย'
        if reason:
            skipped.append((po.ref_no, reason))
            continue
        mark_po_re_approve(po)
        po.refresh_from_db()
        reason = pull_cp_into_po(po, cp)
        if reason:
            skipped.append((po.ref_no, reason))
            continue
        done.append(po)
    return done, skipped

@login_required(login_url='signIn')
@require_http_methods(["POST"])
def pullPOFromComparisonPrice(request, po_id):
    """ดึงข้อมูลร้านที่เลือกในใบเปรียบเทียบราคามาแทนที่ในใบสั่งซื้อฉบับแก้ไข (ราคา รายการสินค้า ผู้จำหน่าย เครดิต ภาษี ที่อยู่ ผู้อนุมัติ)
    ไม่แตะวันที่รับของ ประเภท การส่ง หมายเหตุ ขนส่ง การประเมินร้าน และสถานะอนุมัติ
    ดึงแล้วต้องบันทึก/ส่งอนุมัติใหม่ จึงล้างสถานะรอใบเปรียบเทียบ รับเฉพาะ POST (มี CSRF)"""
    po = get_object_or_404(PurchaseOrder, id = po_id)

    def check(po):
        forbidden = po_edit_forbidden(request.user, po)
        if forbidden:
            return forbidden
        if not po.is_re_approve:
            return HttpResponseForbidden('ดึงข้อมูลจากใบเปรียบเทียบราคาได้เฉพาะใบสั่งซื้อฉบับแก้ไข')
        if not po.cp_id:
            return HttpResponseForbidden('ใบสั่งซื้อนี้ไม่ได้มาจากใบเปรียบเทียบราคา')
        if po.cp.is_cancel:
            return HttpResponseForbidden('ใบเปรียบเทียบราคาถูกยกเลิกแล้ว')
        return None

    forbidden = check(po)
    if forbidden:
        return forbidden

    with transaction.atomic():
        #ล็อกแถวใบสั่งซื้อแล้วเช็คซ้ำ กันคำขอที่ส่งมาพร้อมกันคัดลอกรายการซ้อนกัน
        po = PurchaseOrder.objects.select_for_update().get(id = po_id)
        forbidden = check(po)
        if forbidden:
            return forbidden
        cp = po.cp
        reason = pull_cp_into_po(po, cp)
        if reason:
            messages.error(request, 'ไม่สามารถดึงข้อมูลจากใบเปรียบเทียบราคาได้ เนื่องจาก' + reason)
            return redirect('editPOItem', po_id = po.id, isFromPR = 'False', isReApprove = 'True')

    messages.success(request, 'ดึงข้อมูลจากใบเปรียบเทียบราคา ' + str(cp.ref_no) + ' แล้ว ใบสั่งซื้อกลับเป็นแบบร่าง กรุณาตรวจสอบและกดบันทึกและส่งอนุมัติอีกครั้ง')
    return redirect('editPOItem', po_id = po.id, isFromPR = 'False', isReApprove = 'True')

@login_required(login_url='signIn')
def editPOItem(request, po_id, isFromPR, isReApprove):
    #isReApprove ใน URL ไม่ใช้ตัดสินสิทธิ ใช้สถานะในฐานข้อมูล (po.is_re_approve ตั้งโดย requestPOReApprove) แทน
    po_data = get_object_or_404(PurchaseOrder, id = po_id)
    forbidden = po_edit_forbidden(request.user, po_data)
    if forbidden:
        return forbidden
    #กำลังขอเปลี่ยนแปลงรายละเอียดรายการ (ฉบับแก้ไข) ที่ยังรออนุมัติ
    inReApprove = po_data.is_re_approve

    active = request.session.get('company_code', 'ALL')
    bc = BaseBranchCompany.objects.get(code = active)

    base_po_type = BasePOType.objects.all()

    template_name = 'purchaseOrderItem/editPOItem.html'
    heading_message = 'Model Formset Demo'

    #ถ้า user login แก้ไขรหัสใบสั่งซื้อได้
    isEditPO = is_edit_po_id(request.user)

    #ผู้อนุมัติแก้ได้เฉพาะใบที่ออกจากใบขอซื้อ (PR) ใบที่ออกจาก CP (รวมฉบับแก้ไข) ล็อกตามใบเปรียบเทียบ
    isEditApproverUserPO = can_edit_approver_user_po(
        request.user,
        po_data.cp_id is not None,
        is_re_approve = inReApprove,
    )

    #ดึง item ที่ทำใบ po แล้ว
    #itemList = RequisitionItem.objects.filter(requisit__purchase_requisition_id__isnull = False, is_receive = False, product__isnull = False)
    #เปลี่ยนให้ดึงสินค้าเฉพาะที่ตัดมาจากใบขอซื้อแล้วเท่านั้น 14-09-2022
    itemList = PurchaseOrderItem.objects.values('item__id','item__product__id','item__product_name', 'item__requisit__pr_ref_no', 'item__quantity_pr', 'item__product__unit__id', 'unit__id', 'item__quantity_used', 'quantity', 'po__cp').filter(po__id = po_id).annotate(
                    q_remain = ExpressionWrapper(F('item__quantity_pr') -  (F('item__quantity_used') - F('quantity')) , output_field = models.DecimalField()),
                )
    company = BaseBranchCompany.objects.get(code = request.session.get('company_code', 'ALL'))
    #distributorList = Distributor.objects.filter(affiliated = company.affiliated)
    #distributorList = Distributor.objects.all().values('id','name','credit__id','vat_type__id')

    po_items = PurchaseOrderItem.objects.filter(po = po_id)

    #ใบสั่งซื้อที่สร้างจากใบเปรียบเทียบราคา ล็อกข้อมูลที่มาจากใบเปรียบเทียบ (รายการสินค้า ราคา ชนิดภาษี เครดิต ที่อยู่บริษัท)
    #รวมฉบับแก้ไข (re approve): เปลี่ยนได้ทางเดียวคือแก้ใบเปรียบเทียบแล้วกดดึงข้อมูลจากใบเปรียบเทียบราคา (pullPOFromComparisonPrice)
    isLockPOItem = po_data.cp_id is not None
    #ผู้จำหน่ายของใบที่สร้างจากใบเปรียบเทียบราคา = ร้านที่เลือกในใบเปรียบ เปลี่ยนไม่ได้ (รวมฉบับแก้ไข)
    isLockDistributor = po_data.cp_id is not None and po_data.distributor_id is not None
    locked_price_value = {}
    if isLockPOItem:
        for field in ('total_price', 'discount', 'total_after_discount', 'freight', 'vat', 'amount'):
            locked_price_value[field] = getattr(po_data, field)

    #ใบสั่งซื้อ 1 ใบอาจมีรายการประเมินร้านค้าซ้ำได้ ให้ใช้รายการล่าสุด
    rate_dist = RateDistributor.objects.filter(po = po_id).order_by('-id').first()

    #บันทึกแบบร่างได้เฉพาะใบที่ยังไม่อนุมัติ (ฉบับแก้ไขถูกตั้งเป็นรอดำเนินการแล้ว)
    canSaveDraft = po_data.approver_status_id == 1
    wasDraft = po_data.is_draft

    form = PurchaseOrderForm(instance=po_data)
    if request.method == "POST":
        isDraft = canSaveDraft and is_save_draft(request)
        blockedMsg = None
        formset = PurchaseOrderItemInlineFormset(request.POST, request.FILES, instance=po_data)
        price_form = PurchaseOrderPriceForm(request.POST, instance=po_data)
        form = PurchaseOrderForm(request.POST, request.FILES, instance=po_data)
        form_rate = RateDistributorForm(request.POST, request.FILES, instance=rate_dist)
        if isEditApproverUserPO:
            require_approver_user_po(form)
        if isLockPOItem:
            lock_vat_type_po(form)
            lock_cp_header_po(form)
        if isLockDistributor:
            lock_distributor_po(form)
        if isDraft:
            relax_required_for_draft(form)
            relax_required_for_draft(price_form)
            #แบบร่างยังไม่เลือกผู้จำหน่ายได้ (ฟอร์มประเมินร้านค้าบังคับ distributor)
            relax_required_for_draft(form_rate)
        price_ok = price_form.is_valid()
        #บันทึกและส่งอนุมัติ: ยอดตั้งแต่วงเงิน CAAPO ขึ้นไปห้ามบันทึก (ใบจากใบเปรียบเทียบราคาไม่เช็ค)
        #บันทึกและส่งอนุมัติ: จำนวนเงินรวมทั้งสิ้นต้องมากกว่า 0 (ใบที่ล็อกราคาจากใบเปรียบเทียบใช้ยอดเดิมของใบ)
        if price_ok and not isDraft:
            price_ok = check_po_amount_positive(price_form, locked_price_value.get('amount'))
        if price_ok and canSaveDraft and not isDraft:
            price_ok = check_po_amount_over_max(price_form, po_data)
        if formset.is_valid() and price_ok and form.is_valid() and form_rate.is_valid():
            #เลือกสินค้าได้เฉพาะรายการที่อยู่ในใบสั่งซื้อนี้ (itemList)
            if formset_has_item_outside(formset, set(po_items.values_list('item_id', flat = True))):
                return item_outside_response()
            #ใบสั่งซื้อฉบับแก้ไขจากใบเปรียบเทียบราคา กดบันทึกและส่งอนุมัติ: ผลขึ้นกับสถานะใบเปรียบเทียบและความตรงกัน
            #ตรวจความตรงกันจากข้อมูลที่บันทึกแล้ว (รายการอยู่ในฐานข้อมูลหลัง formset.save) จึงบันทึกทั้งหมดใน transaction เดียว
            #ถ้าไม่ผ่าน (blocked_*) rollback ทั้งหมด ไม่มีอะไรถูกบันทึก
            followCP = inReApprove and po_data.cp_id is not None and not isDraft
            with transaction.atomic():
                #ล็อกแถวใบเปรียบเทียบก่อนเขียนใบสั่งซื้อ (ลำดับล็อก CP -> PO เหมือน printCPApprove/ยกเลิก CP กัน deadlock)
                #กันใบเปรียบเทียบเปลี่ยนสถานะระหว่างตัดสินผล submit_po_follow_cp และกันเขียนทับสถานะอนุมัติที่เพิ่งบันทึก
                locked_cp = None
                if po_data.cp_id:
                    locked_cp = ComparisonPrice.objects.select_for_update().filter(id = po_data.cp_id).first()
                # save ราคาใบ po
                price = price_form.save(commit=False)
                #คงราคาเดิมไว้ ถ้าใบสั่งซื้อสร้างจากใบเปรียบเทียบราคา
                for field, value in locked_price_value.items():
                    setattr(price, field, value)
                if not price.discount:
                    price.discount = 0.00
                if not price.freight:
                    price.freight = 0.00

                're approve po'
                if inReApprove:
                    #เปิดให้ผู้อนุมัติ อนุมัติรายการใหม่
                    price.approver_status_id = 1
                    price.approver_update = None
                    price.auto_approved_by_cp = False
                    #เปลี่ยนสถานะยกเลิก เป็นรายการปกติ
                    price.is_cancel = False
                    price.cancel_reason = None
                #บันทึกแบบร่าง ยังไม่ส่งไปหาผู้อนุมัติ / บันทึกและส่งอนุมัติ
                if canSaveDraft:
                    price.is_draft = isDraft
                #บันทึกแบบร่างแล้วไม่รอใบเปรียบเทียบอีก (ส่งอนุมัติใหม่จะตั้งค่านี้ตามผลของ submit_po_follow_cp)
                if isDraft:
                    price.is_wait_cp = False
                #ใบที่ออกจากใบเปรียบเทียบราคา (ที่อนุมัติแล้ว) ซึ่งเคยบันทึกแบบร่างไว้ ให้อนุมัติอัตโนมัติตอนส่ง
                #ฉบับแก้ไขต้องให้ผู้อนุมัติอนุมัติใหม่เสมอ
                if wasDraft and not isDraft and price.cp_id and not inReApprove:
                    auto_approve_po_from_cp(price, price.cp)
                price.save()

                #ประเมินร้านค้า
                rate_contact = form_rate.save(commit=False)
                rate_contact.po = po_data
                rate_contact.organizer_user = po_data.stockman_user
                #ประเมินผู้จำหน่ายของใบสั่งซื้อนี้เสมอ (ช่อง distributor ในฟอร์มประเมินอาจว่าง ทำให้คะแนนหายเงียบๆ)
                rate_contact.distributor_id = po_data.distributor_id or rate_contact.distributor_id
                if rate_contact.distributor_id and rate_contact.price_rate and rate_contact.quantity_rate and rate_contact.service_rate and rate_contact.safety_rate:
                    rate_contact.save()

                po_form = form.save()
                #แก้เลขที่ผูก cp po_ref_no (บันทึกเฉพาะช่องนี้ ไม่เขียนทับสถานะอนุมัติของใบเปรียบเทียบ)
                if locked_cp is not None:
                    locked_cp.po_ref_no = po_form.ref_no
                    locked_cp.save(update_fields = ['po_ref_no'])

                # save po item
                #ไม่บันทึกการแก้ไขรายการสินค้า ถ้าใบสั่งซื้อสร้างจากใบเปรียบเทียบราคา (รายการมาจากใบเปรียบเทียบ/ปุ่มดึงข้อมูลเท่านั้น)
                #ฉบับแก้ไขที่ส่งอนุมัติยังต้องผ่าน submit_po_follow_cp ด้านล่าง
                if isLockPOItem:
                    if not followCP:
                        return redirect_list_focus('viewPO', price, request) #กลับหน้ารายการ แล้วเลื่อนไปที่แถวของใบนี้
                else:
                    instances = formset.save(commit=False)
                    for instance in instances:
                        instance.save()
                        try:
                            r_item = RequisitionItem.objects.get(id = instance.item.id)
                            #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
                            sum_po_cp = calculateSumQuantityCPAndPOItem(instance.item)
                            remain = r_item.quantity_pr - sum_po_cp

                            r_item.quantity_used = sum_po_cp

                            if remain <= 0:
                                r_item.is_used = True
                                r_item.save()
                                #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                                check_item = RequisitionItem.objects.filter(requisit = r_item.requisit, is_used = False).distinct()
                                if not check_item:
                                    try:
                                        pr = PurchaseRequisition.objects.get(requisition = r_item.requisit)
                                        pr.is_complete = True
                                        pr.save()
                                    except:
                                        pass
                            else:
                                r_item.is_used = False
                                r_item.save()
                                pr = PurchaseRequisition.objects.get(requisition = r_item.requisit)
                                pr.is_complete = False
                                pr.save()
                        except RequisitionItem.DoesNotExist:
                            pass
                    for obj in formset.deleted_objects:
                        try:
                            d_item = RequisitionItem.objects.get(id = obj.item.id)
                            d_item.quantity_used = calculateSumQuantityCPAndPOItem(obj.item) - obj.quantity
                            d_item.is_used = False
                            d_item.save()
                            #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                            check_item = RequisitionItem.objects.filter(requisit = d_item.requisit, is_used = False).distinct()
                            if check_item:
                                try:
                                    pr = PurchaseRequisition.objects.get(requisition = d_item.requisit)
                                    pr.is_complete = False
                                    pr.save()
                                except:
                                    pass
                        except RequisitionItem.DoesNotExist:
                            pass
                        obj.delete()
                    formset.save_m2m()
                if followCP and locked_cp is not None:
                    cp_outcome = submit_po_follow_cp(price, locked_cp)
                    if cp_outcome == 'blocked_mismatch':
                        blockedMsg = 'ราคา/รายการไม่ตรงกับใบเปรียบเทียบราคา ต้องรอใบเปรียบเทียบอนุมัติก่อน หรือกดดึงข้อมูลจากใบเปรียบเทียบราคา'
                    elif cp_outcome == 'blocked_cp':
                        blockedMsg = 'ใบเปรียบเทียบราคา %s ไม่อนุมัติหรือถูกยกเลิก ไม่สามารถส่งอนุมัติใบสั่งซื้อได้' % (locked_cp.ref_no,)
                    if blockedMsg:
                        transaction.set_rollback(True)
                    else:
                        price.save()
            if not blockedMsg:
                return redirect_list_focus('viewPO', price, request) #กลับหน้ารายการ แล้วเลื่อนไปที่แถวของใบนี้
        #บันทึกไม่ผ่าน แจ้งเตือนช่องที่ผิด (บางช่องอยู่ใน hidden input ผู้ใช้มองไม่เห็น)
        if blockedMsg:
            #ส่งอนุมัติไม่ได้ (ข้อมูลที่บันทึกถูก rollback แล้ว) แสดงหน้าเดิม
            messages.error(request, blockedMsg)
        else:
            messages.error(request, 'บันทึก' + ('แบบร่าง' if isDraft else '') + 'ไม่สำเร็จ: ' + ', '.join(collect_form_errors([form, price_form, form_rate], formset)))
    else:
        formset = PurchaseOrderItemInlineFormset(instance=po_data)
        price_form = PurchaseOrderPriceForm(instance=po_data)
        form = PurchaseOrderForm(instance=po_data)
        form_rate = RateDistributorForm(instance=rate_dist)
        if isEditApproverUserPO:
            require_approver_user_po(form)
        if isLockPOItem:
            lock_vat_type_po(form)
            lock_cp_header_po(form)
        if isLockDistributor:
            lock_distributor_po(form)

    #ตั้งค่า readonly ให้ช่องรายการสินค้าและราคา ถ้าใบสั่งซื้อสร้างจากใบเปรียบเทียบราคา
    if isLockPOItem:
        set_readonly_po_item_and_price(formset, price_form)

    po = PurchaseOrder.objects.get(id = po_id)
    items = PurchaseOrderItem.objects.filter(po = po_id)

    new_pr_id = dict()
    if items:
        for obj in items:
            if obj.item.requisit.purchase_requisition_id not in new_pr_id:
                new_pr_id[obj.item.requisit.purchase_requisition_id] = obj

    new_pr = dict()
    for id in new_pr_id:
        try:
            pr = PurchaseRequisition.objects.get(id = id)
            new_pr[pr] = pr
        except PurchaseRequisition.DoesNotExist:
            pass

    #รายละเอียดที่อยู่ตามจดทะเบียน ใช้เปลี่ยนหัวเอกสารเมื่อเลือกที่อยู่ใหม่
    address_company_info = {
        str(a.id): {'name_th': a.name_th or '', 'address': a.address or '', 'tel': a.tel or '', 'tex': a.tex or '', 'branch': a.branch or ''}
        for a in form.fields['address_company'].queryset
    }

    #'distributorList': distributorList,
    context = {
        'po':po,
        'po_items':po_items,
        'address_company_info': address_company_info,
        'po_page': "tab-active",
        'po_show': "show",
        'formset': formset,
        'price_form':price_form,
        'form': form,
        'form_rate': form_rate,
        'isFromPR':isFromPR,
        'isLockPOItem':isLockPOItem,
        'isLockDistributor':isLockDistributor,
        'canSaveDraft':canSaveDraft,
        #ใบสั่งซื้อจากใบเปรียบเทียบราคาที่ใบเปรียบเทียบยังอนุมัติไม่ครบ / ฉบับแก้ไขที่ไม่ตรงกับใบเปรียบเทียบ
        'cpNotApproved': po.cp_id is not None and not cp_fully_approved(po.cp),
        'cpBlocked': po.cp_id is not None and cp_blocked(po.cp),
        'cpMismatch': inReApprove and po.cp_id is not None and not po_matches_cp(po, po.cp),
        #ฉบับแก้ไขแบบร่างที่ตรงกับใบเปรียบเทียบที่อนุมัติครบแล้ว แต่ใบเปรียบเทียบไม่ได้อนุมัติในรอบนี้ (หรือฉบับแก้ไขเก่าไม่มีเวลาขอเปลี่ยนแปลง)
        #ส่งแล้วไม่อนุมัติอัตโนมัติ ต้องไปให้ผู้อนุมัติใบสั่งซื้อ
        'cpApprovedSendToApprover': bool(
            inReApprove and po.is_draft and po.cp_id and cp_fully_approved(po.cp)
            and po_matches_cp(po, po.cp) and not po_can_follow_cp_approval(po, po.cp)
        ),
        #ปุ่มดึงข้อมูลจากใบเปรียบเทียบราคา (เฉพาะฉบับแก้ไขที่มาจากใบเปรียบเทียบที่ยังไม่ยกเลิก และยังไม่มีการรับสินค้า)
        'canPullFromCP': bool(inReApprove and po.cp_id and not po.cp.is_cancel and not po_has_receipt(po)),
        #เช็ควงเงินเฉพาะปุ่มบันทึกและส่งอนุมัติ (มีเฉพาะใบที่ยังรออนุมัติ)
        'poAmountMax': po_amount_max_without_cp(po) if canSaveDraft else None,
        'itemList':itemList,
        'new_pr':new_pr,
        'isEditPO':isEditPO,
        'isEditApproverUserPO':isEditApproverUserPO,
        'bc':bc,
        'base_po_type':base_po_type,
        'rate_dist': rate_dist,
        'heading': heading_message,
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, template_name, context)

@login_required(login_url='signIn')
def viewPOApprove(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    data = PurchaseOrder.objects.filter(approver_status_id = 1, amount__isnull = False, amount__gt = 0, is_draft = False, branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = PurchaseOrderFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
                'pos':dataPage,
                'filter':myFilter,
                'ap_po_page': "tab-active",
                'ap_po_show': "show",
                active :"active show",
                "colorNav":"enableNav"
              }

    return render(request,'purchaseOrderApprove/viewPOApprove.html',context)

#ใบสั่งซื้อถัดไปที่รออนุมัติของ user (เงื่อนไขเดียวกับหน้า home)
def next_po_approve(request, company_in, permiss_po, exclude_id):
    q = Q(approver_user = request.user, branch_company__code__in = company_in)
    if permiss_po:
        q |= Q(approver_user__isnull = True, cp__isnull = True, branch_company__code__in = permiss_po)
    return PurchaseOrder.objects.filter(q, approver_status = 1, amount__isnull = False, amount__gt = 0, is_draft = False).exclude(id = exclude_id).first()

def editPOApprove(request, po_id, isFromHome):
    active = request.session.get('company_code', 'ALL')

    try:
        company_in = findCompanyIn(request)
    except:
        company_in = BaseBranchCompany.objects.filter(code = active).values('code')

    base_po_type = BasePOType.objects.all()
    po = PurchaseOrder.objects.get(id = po_id)
    bc = BaseBranchCompany.objects.get(code = po.branch_company)

    items = PurchaseOrderItem.objects.filter(po = po)
    new_pr_id = dict()
    if items:
        for obj in items:
            if obj.item.requisit.purchase_requisition_id not in new_pr_id:
                new_pr_id[obj.item.requisit.purchase_requisition_id] = obj

    new_pr = dict()
    for id in new_pr_id:
        try:
            pr = PurchaseRequisition.objects.get(id = id)
            new_pr[pr] = pr
        except PurchaseRequisition.DoesNotExist:
            pass

    #get permission with position login
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)

        permiss = BasePermission.objects.filter(codename ='CAAPO')
        permiss_po = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename='CAAPO', branch_company__code__in = company_in).values('branch_company__code')
    except:
        permiss_po  = None


    #ใบสั่งซื้อที่ fix ตามสิทธิ
    isPermiss = False
    isPermiss_po1 = False
    isPermiss_po2 = False

    #เคสที่ดึงมาจากใบเปรียบเทียบมีชื่อคนอนุมัติอยู่แล้ว
    if request.user.is_authenticated:
        try:
            #ดึงข้อมูล PurchaseOrder
            isPermiss_po1 = PurchaseOrder.objects.filter(id = po_id, approver_user = request.user, is_draft = False, branch_company__code__in = company_in).exists() #หาสถานะรอดำเนินการของผู้อนุมัติ
        except PurchaseOrder.DoesNotExist:
            pass

    #ถ้าเป็นผู้อนุมัติที่มีสิทธิ
    if permiss_po:
        try:
            #ดึงข้อมูล PurchaseOrder
            isPermiss_po2 = PurchaseOrder.objects.filter(id = po_id, approver_status = 1, amount__isnull = False, amount__gt = 0, is_draft = False, approver_user__isnull = True, cp__isnull = True, branch_company__code__in = permiss_po).exists() #หาสถานะรอดำเนินการของผู้อนุมัติ
        except PurchaseOrder.DoesNotExist:
            pass

    if isPermiss_po1 or isPermiss_po2:
        isPermiss = True

    '''
    if po_item:
        if permiss_po and not po_item.approver_user:
            isPermiss  = True
        elif po_item.approver_user == request.user:
            isPermiss  = True    
    '''

    if request.method == 'POST':
        post_status = request.POST['status'] or None
        status = BaseApproveStatus.objects.get(name = post_status)

        reject_reason = get_reject_reason(request, status)
        if reject_reason is False:
            return redirect('editPOApprove', po_id = po_id, isFromHome = isFromHome)

        with transaction.atomic():
            #ใบสั่งซื้อจากใบเปรียบเทียบราคา อนุมัติได้เมื่อใบเปรียบเทียบอนุมัติครบแล้วเท่านั้น (ไม่อนุมัติ/ปฏิเสธได้เสมอ)
            #ล็อกแถวใบเปรียบเทียบก่อนใบสั่งซื้อ (ลำดับเดียวกับ printCPApprove) กันใบเปรียบเทียบถูกขอเปลี่ยนแปลงระหว่างตรวจ
            if po.cp_id and status.id == 2:
                locked_cp = ComparisonPrice.objects.select_for_update().filter(id = po.cp_id).first()
                if locked_cp is not None and not cp_fully_approved(locked_cp):
                    messages.error(request, 'ยังอนุมัติไม่ได้ ใบเปรียบเทียบราคา %s ยังไม่อนุมัติครบ' % (locked_cp.ref_no,))
                    return redirect('editPOApprove', po_id = po_id, isFromHome = isFromHome)

            obj = PurchaseOrder.objects.get(id = po_id)
            #ผู้อนุมัติ
            if(isPermiss):
                obj.approver_status = status
                obj.approver_user_id = request.user.id
                obj.approver_update = datetime.datetime.now()
                if reject_reason:
                    obj.reject_reason = reject_reason
            obj.save()
        return redirect('editPOApprove', po_id = po_id, isFromHome = isFromHome)

    #อนุมัติแล้ว แสดงปุ่มรายการถัดไปแทนปุ่มปริ้น
    next_po = None
    if request.user.is_authenticated and po.approver_user_id == request.user.id and po.approver_status_id != 1:
        next_po = next_po_approve(request, company_in, permiss_po, po.id)

    context = {
                'po':po,
                'items':items,
                'isPermiss':isPermiss,
                #ใบสั่งซื้อจากใบเปรียบเทียบราคาที่ใบเปรียบเทียบยังอนุมัติไม่ครบ กดอนุมัติไม่ได้ (ไม่อนุมัติได้)
                'cpBlocksApprove': bool(po.cp_id and po.approver_status_id == 1 and not cp_fully_approved(po.cp)),
                'isFromHome':isFromHome,
                'next_po':next_po,
                'new_pr':new_pr,
                'bc':bc,
                'base_po_type':base_po_type,
                'ap_po_page': "tab-active",
                'ap_po_show': "show",
                active :"active show",
			    "disableTab":"disableTab",
			    "colorNav":"disableNav"
    }
    return render(request, 'purchaseOrderApprove/editPOApprove.html',context)

def split_draft_tab(request, data, rejected = None):
    """แท็ป กำลังดำเนินการ (ไม่ใช่แบบร่าง) / แบบร่าง / ไม่อนุมัติ ของหน้ารายการ
    rejected = queryset รายการที่ไม่อนุมัติ (None = ไม่มีแท็ปไม่อนุมัติ)
    คืน queryset เฉพาะแท็ปที่เลือก และ context สำหรับ _draft_tabs.html"""
    tabs = ['process', 'draft']
    if rejected is not None:
        tabs.append('reject')
    tab = request.GET.get('tab') if request.GET.get('tab') in tabs else 'process'

    #query string ของตัวกรอง (ไม่รวม tab และ page) ใช้ต่อท้ายลิงก์แท็ป
    tab_qs = request.GET.copy()
    for key in ('tab', 'page', 'focus'):
        tab_qs.pop(key, None)

    tab_context = {
        'tab': tab,
        'tab_qs': tab_qs.urlencode(),
        'count_draft': data.filter(is_draft = True).count(),
        'count_process': data.filter(is_draft = False).count(),
        'count_reject': rejected.count() if rejected is not None else None,
    }

    if tab == 'reject':
        return rejected, tab_context
    return data.filter(is_draft = (tab == 'draft')), tab_context

DOC_LABELS = {
    'Requisition': 'ใบขอเบิก',
    'PurchaseRequisition': 'ใบขอซื้อ',
    'ComparisonPrice': 'ใบเปรียบเทียบราคา',
    'PurchaseOrder': 'ใบสั่งซื้อ/ใบสั่งจ้าง',
}

def doc_saved_message(request, doc):
    """ข้อความแจ้งหลังบันทึก (แสดงด้วย _messages_alert.html ที่หน้ารายการ) เช่น
    "บันทึกแบบร่างใบขอซื้อ RS... เรียบร้อยแล้ว" / "บันทึกและส่งอนุมัติใบสั่งซื้อ S... เรียบร้อยแล้ว"
    แบบร่าง → บันทึกแบบร่าง, ยังรอตรวจสอบ/อนุมัติ → บันทึกและส่งอนุมัติ,
    อนุมัติแล้ว → บันทึกการแก้ไข, เอกสารที่ไม่มีแบบร่าง (ใบขอเบิก) → บันทึก"""
    label = DOC_LABELS.get(type(doc).__name__, 'เอกสาร')
    if not hasattr(doc, 'is_draft'):
        action = 'บันทึก'
    elif doc.is_draft:
        action = 'บันทึกแบบร่าง'
    elif 1 in (getattr(doc, 'examiner_status_id', None), getattr(doc, 'approver_status_id', None)):
        action = 'บันทึกและส่งอนุมัติ'
    else:
        action = 'บันทึกการแก้ไข'
    ref_no = (' ' + doc.ref_no) if getattr(doc, 'ref_no', None) else ''
    messages.info(request, action + label + ref_no + ' เรียบร้อยแล้ว')

def redirect_list_focus(url_name, doc, request = None):
    """หลังบันทึก กลับไปหน้ารายการแล้วเลื่อนไปที่แถวของเอกสารนี้ (_focus_row.html)
    แบบร่าง → แท็ปแบบร่าง / บันทึกและส่งอนุมัติ → แท็ปกำลังดำเนินการ
    เอกสารที่ไม่มีแบบร่าง (เช่น ใบขอเบิก) ไม่ส่ง tab
    ส่ง request มาด้วย = แจ้งผลการบันทึกด้านบนหน้ารายการ (doc_saved_message)"""
    if request is not None:
        doc_saved_message(request, doc)
    tab = ''
    if hasattr(doc, 'is_draft'):
        tab = 'tab=' + ('draft' if doc.is_draft else 'process') + '&'
    return redirect(reverse(url_name) + '?' + tab + 'focus=' + str(doc.id))

def focus_page(request, data, paginator):
    """?focus=<id>: ถ้าไม่ได้ระบุหน้า ให้เปิดหน้าที่มีเอกสารนั้นอยู่
    คืน (page, focus_id) — focus_id ใช้ไฮไลต์แถวใน template"""
    page = request.GET.get('page')
    focus_id = request.GET.get('focus', '')
    focus_id = int(focus_id) if focus_id.isdigit() else None
    if focus_id and not page:
        ids = list(data.values_list('id', flat = True))
        if focus_id in ids:
            page = ids.index(focus_id) // paginator.per_page + 1
    return page, focus_id

@login_required(login_url='signIn')
def viewComparePricePO(request):
    active = request.session.get('company_code', 'ALL')

    #data = ComparisonPrice.objects.filter(Q(examiner_status_id = 1) | Q(approver_status_id = 1))
    data = ComparisonPrice.objects.filter(Q(po_ref_no = "") & ~Q(examiner_status_id = 3) & ~Q(approver_status_id = 3) & ~Q(special_approver_status_id = 3) | (Q(examiner_status_id = 1) & Q(is_re_approve = True)), is_cancel = False, branch_company__code = active)

    rejected = ComparisonPrice.objects.filter(Q(examiner_status_id = 3) | Q(approver_status_id = 3) | Q(special_approver_status_id = 3), is_cancel = False, branch_company__code = active)

    #กรองข้อมูล
    myFilter = ComparisonPriceFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter, rejected)
    if suggest:
        return suggest
    data = myFilter.qs
    rejected = ComparisonPriceFilter(request.GET, queryset = rejected).qs

    #แท็ป กำลังดำเนินการ (ไม่ใช่แบบร่าง) / แบบร่าง / ไม่อนุมัติ
    data, tab_context = split_draft_tab(request, data, rejected)

    prs = ComparisonPriceItem.objects.values('item__requisit__pr_ref_no','item__requisit__purchase_requisition_id','cp').annotate(Count('item')).order_by().filter(item__count__gt=0, cp__in=data)
    #ผู้จำหน่าย/ราคา และสถานะ แสดงในตารางทุกแถว ดึงมาทีเดียว
    data = data.select_related('organizer', 'examiner_status', 'approver_status', 'special_approver_status').prefetch_related('comparisonpricedistributor_set__distributor')
    #สร้าง page
    p = Paginator(data, 10)
    #?focus=<cp id> (หลังบันทึก): เปิดหน้าที่มีใบนั้นอยู่ แล้วเลื่อนไปที่แถว
    page, focus_id = focus_page(request, data, p)
    dataPage = p.get_page(page)

    #แท็ปไม่อนุมัติ: ปุ่มขอเปลี่ยนแปลงรายละเอียดรายการ (สิทธิเดียวกับหน้า showComparePricePO)
    if tab_context['tab'] == 'reject':
        for cp in dataPage:
            cp.can_re_approve = can_request_cp_re_approve(request.user, cp)
    attach_cp_item_list(dataPage)
    context = {
        'cps':dataPage,
        'focus_id': focus_id,
        'prs': prs,
        'filter':myFilter,
        'cp_page': "tab-active",
        'cp_show': "show",
        active :"active show",
        "colorNav":"enableNav",
        **tab_context,
    }

    return render(request, 'comparePricePO/viewComparePricePO.html',context)

def createComparePricePO(request):
    form = ComparisonPriceForm(request.POST or None, initial={'organizer': request.user.id, 'approver_status':1, 'examiner_status':1})
    if form.is_valid():
        new_contact = form.save()
        return HttpResponseRedirect(reverse('createComparePricePOItem', args=(new_contact.pk, 'False')))

    context = {
        'form':form,
        'cp_page': "tab-active",
        'cp_show': "show",
    }
    return render(request, 'comparePricePO/createComparePricePO.html', context)

def editComparePricePO(request, cp_id):
    cp = ComparisonPrice.objects.get(id=cp_id)
    form = ComparisonPriceForm(instance=cp)
    if request.method == 'POST':
        form = ComparisonPriceForm(request.POST, instance=cp)
        if form.is_valid():
            doc_saved_message(request, form.save())
            return redirect('viewComparePricePO')

    context = {
        'form':form,
        'cp_page': "tab-active",
        'cp_show': "show",
    }

    return render(request, 'comparePricePO/createComparePricePO.html', context)

def removeComparePricePO(request, cp_id):
    cp = ComparisonPrice.objects.get(id = cp_id)

    bidder = ComparisonPriceDistributor.objects.filter(cp = cp_id)

    #ลบ item ใน ComparisonPriceItem ด้วย
    items = ComparisonPriceItem.objects.filter(cp = cp_id)
    for obj in items:
        try:
            d_item = RequisitionItem.objects.get(id = obj.item.id)
            #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
            cp_sum_quantity = calculateSumQuantityCPItem(obj.item, cp_id)
            sum_po_cp = calculateSumQuantityCPAndPOItem(obj.item)
            remain = d_item.quantity_pr - (sum_po_cp - cp_sum_quantity)

            d_item.quantity_used = sum_po_cp - cp_sum_quantity

            if remain <= 0:
                d_item.is_used = True
                d_item.save()
            else:
                d_item.is_used = False
                d_item.save()

            #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
            check_item = RequisitionItem.objects.filter(requisit = d_item.requisit, is_used = False).distinct()
            if check_item:
                try:
                    pr = PurchaseRequisition.objects.get(requisition = d_item.requisit)
                    pr.is_complete = False
                    pr.save()
                except:
                    pass
        except RequisitionItem.DoesNotExist:
            pass
    items.delete()

    #ลบผู้จำหน่าย
    bidder.delete()

    #ลบใบเปรียบเทียบทีหลัง
    cp.delete()
    return redirect('viewComparePricePO')

def prepareComparePricePO(request):
    cp = ComparisonPrice.objects.create(
        organizer = request.user,
        approver_status_id = 1,
        examiner_status_id = 1,
    )
    cp.save()
    return HttpResponseRedirect(reverse('createComparePricePOItem', args=(cp.id, 'False')))

def user_in_branch_company(user, branch_company):
    """user อยู่ในบริษัท (BaseBranchCompany) ของเอกสารหรือไม่"""
    return branch_company is not None and BaseBranchCompany.objects.filter(
        userprofile__user = user, code = branch_company.code).exists()

def is_cp_owner(user, cp):
    """ผู้จัดทำใบเปรียบเทียบราคา (organizer) หรือ superuser"""
    return user.is_superuser or (cp.organizer_id is not None and cp.organizer_id == user.id)

def can_request_cp_re_approve(user, cp):
    """ขอเปลี่ยนแปลงรายละเอียดใบเปรียบเทียบราคาได้: superuser หรือจัดซื้อที่เป็นผู้จัดทำและอยู่บริษัทของใบ"""
    return user.is_superuser or (
        is_purchasing(user) and is_cp_owner(user, cp) and user_in_branch_company(user, cp.branch_company))

def can_cancel_cp(user, cp):
    """ขอยกเลิกรายการใบเปรียบเทียบราคาได้: ผู้จัดทำ (organizer) หรือ superuser
    เฉพาะใบที่ยังไม่ยกเลิก และตรวจสอบแล้ว หรืออยู่ในฉบับแก้ไข (เหมือนเงื่อนไขแสดงปุ่ม)"""
    return is_cp_owner(user, cp) and not cp.is_cancel and (cp.examiner_status_id != 1 or cp.is_re_approve)

def cp_edit_forbidden(user, cp):
    """หน้าแก้ไขใบเปรียบเทียบราคา คืน HttpResponseForbidden ถ้าแก้ไม่ได้ ไม่งั้นคืน None
    - แก้ได้เฉพาะผู้จัดทำ (organizer) หรือ superuser
    - แก้ได้เฉพาะใบที่ยังรอตรวจสอบ (รวมฉบับแก้ไขที่ requestCPReApprove ตั้งกลับเป็นรอตรวจสอบ)
      ใบที่ตรวจสอบ/อนุมัติแล้ว ต้องขอเปลี่ยนแปลงรายละเอียดรายการก่อน (รวมถึง superuser)"""
    if not is_cp_owner(user, cp):
        return HttpResponseForbidden('ไม่มีสิทธิแก้ไขใบเปรียบเทียบราคานี้')
    if cp.examiner_status_id != 1:
        return HttpResponseForbidden('แก้ไขได้เฉพาะใบเปรียบเทียบราคาที่ยังรอตรวจสอบ กรุณาขอเปลี่ยนแปลงรายละเอียดรายการก่อน')
    return None

def get_cpd_of_cp(cp_id, cpd_id):
    """ร้านค้า (ComparisonPriceDistributor) ต้องอยู่ในใบเปรียบเทียบราคาตาม URL"""
    return get_object_or_404(ComparisonPriceDistributor, id = cpd_id, cp_id = cp_id)

@login_required(login_url='signIn')
@require_http_methods(["POST"])
def requestCPReApprove(request, cp_id):
    """ขอเปลี่ยนแปลงรายละเอียดรายการใบเปรียบเทียบราคา (ฉบับแก้ไข)
    สถานะการอนุมัติกลับเป็นรอดำเนินการ และเป็นแบบร่างก่อน
    ผู้ตรวจสอบ/ผู้อนุมัติจะอนุมัติได้หลังกด "บันทึกและส่งอนุมัติ"
    ใบที่ยกเลิกแล้ว จะกลับเป็นรายการปกติตอนกด "บันทึกและส่งอนุมัติ" (printComparePricePO)
    รับเฉพาะ POST (มี CSRF) และเฉพาะ can_request_cp_re_approve"""
    cp = get_object_or_404(ComparisonPrice, id = cp_id)
    if not can_request_cp_re_approve(request.user, cp):
        return HttpResponseForbidden('ไม่มีสิทธิขอเปลี่ยนแปลงรายละเอียดใบเปรียบเทียบราคานี้')

    #เหมือนเงื่อนไขแสดงปุ่ม: ใบที่ตรวจสอบแล้ว หรือใบที่ยกเลิกแล้ว
    if cp.examiner_status_id != 1 or cp.is_cancel:
        cp.is_re_approve = True
        cp.reject_reason = None
        cp.approver_status_id = 1
        cp.approver_update = None

        cp.examiner_status_id = 1
        cp.examiner_update= None
        #ถ้าเป็นแบบพิเศษยอดเกิน 200,000
        if cp.is_special_approve_cm:
            #ล็อกผู้อนุมัติพิเศษ ถ้าบริษัทมีผู้มีสิทธิ CASCP คนเดียว (มีหลายคนให้เลือกใหม่)
            cp.special_approver_user = sole_special_approver(cp)
            cp.special_approver_status_id = 1
            cp.special_approver_update = None
        else:
            cp.special_approver_user = None
            cp.special_approver_status_id = 4
            cp.special_approver_update = None

        #ฉบับแก้ไขต้องเป็นแบบร่างก่อน ผู้ตรวจสอบ/ผู้อนุมัติจะอนุมัติได้หลังกด "บันทึกและส่งอนุมัติ"
        cp.is_draft = True
        cp.save()
    return redirect('createComparePricePOItem', cp_id = cp.id, isReApprove = 'False')

@login_required(login_url='signIn')
def createComparePricePOItem(request, cp_id, isReApprove):
    active = request.session.get('company_code', 'ALL')
    cp = get_object_or_404(ComparisonPrice, id=cp_id)
    forbidden = cp_edit_forbidden(request.user, cp)
    if forbidden:
        return forbidden

    #ดึง item ที่ทำใบ po แล้ว
    #itemList = RequisitionItem.objects.filter(requisit__purchase_requisition_id__isnull = False, is_receive = False, product__isnull = False)
    #เปลี่ยนให้ดึงสินค้าเฉพาะที่ตัดมาจากใบขอซื้อแล้วเท่านั้น 14-09-2022
    itemList = ComparisonPriceItem.objects.values('item__id','item__product__id','item__product_name', 'item__requisit__pr_ref_no', 'item__quantity_pr', 'item__product__unit__id').filter(cp = cp_id)
    #
    company = BaseBranchCompany.objects.get(code = request.session.get('company_code', 'ALL'))
    #distributorList = Distributor.objects.filter(affiliated = company.affiliated)
    #distributorList = Distributor.objects.all().values('id','name','credit__id','vat_type__id')

    #ร้านแรก
    try:
        bidder = ComparisonPriceDistributor.objects.filter(cp = cp_id).order_by('id').first()
        bidder_oldest = bidder.id
    except (ComparisonPriceDistributor.DoesNotExist, AttributeError):
        bidder_oldest = None

    #ร้านทั้งหมดในใบเปรียบเทียบ
    try:
        bidder_have = ComparisonPriceDistributor.objects.filter(cp = cp_id)
    except (ComparisonPriceDistributor.DoesNotExist, AttributeError):
        bidder_have = None

    if request.method == 'GET':
        #ขอเปลี่ยนแปลงรายละเอียดรายการ (re approve) ย้ายไปทำที่ requestCPReApprove (POST) แล้ว GET ไม่เปลี่ยนข้อมูล
        bookform = CPDModelForm(request.GET or None, initial={'cp': cp_id})
        formset = CPitemFormset(queryset=ComparisonPriceItem.objects.none())

    elif request.method == 'POST':
        bookform = CPDModelForm(request.POST or None, request.FILES, initial={'cp': cp_id})
        #queryset ว่าง: เพิ่มได้เฉพาะแถวใหม่ ไม่งั้น form-N-id ชี้ไปแก้แถวของใบอื่นได้
        formset = CPitemFormset(request.POST, queryset=ComparisonPriceItem.objects.none())
        if bookform.is_valid() and formset.is_valid():
            #เลือกสินค้าได้เฉพาะรายการที่อยู่ในใบเปรียบเทียบราคานี้ (itemList)
            if formset_has_item_outside(formset, cp_item_ids(cp.id)):
                return item_outside_response()
            # first save this book, as its reference will be used in `Author`
            book = bookform.save(commit=False)
            #ไม่เชื่อค่า cp จาก form (hidden input) ผูกกับใบตาม URL ที่ตรวจสิทธิแล้ว
            book.cp = cp
            if not book.discount:
                book.discount = 0.00
            if not book.freight:
                book.freight = 0.00
            book.save()

            for form in formset:
                # so that `book` instance can be attached.
                if form.cleaned_data.get('item'):
                    cpi = form.save(commit=False)
                    cpi.bidder = book 
                    cpi.cp = cp_id
                    cpi.save()
                    #ตัดสินค้าหน้า PR
                    try:
                        r_item = RequisitionItem.objects.get(id = cpi.item.id)
                        #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
                        sum_po_cp = calculateSumQuantityCPAndPOItem(cpi.item)
                        remain = r_item.quantity_pr - sum_po_cp

                        r_item.quantity_used = sum_po_cp

                        if remain <= 0:
                            r_item.is_used = True
                            r_item.save()
                        else:
                            r_item.is_used = False
                            r_item.save()

                        #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                        checkRequisitionItemAllUsed(r_item.requisit)

                    except RequisitionItem.DoesNotExist:
                        pass
            return redirect('createComparePricePOItem', cp_id = cp_id, isReApprove = 'False')

    cpd = ComparisonPriceDistributor.objects.filter(cp = cp_id)
    cp_item = ComparisonPriceItem.objects.filter(cp = cp_id)
    
    #'distributorList': distributorList,
    context = {
        'link_cp_id':cp_id,
        'cpd':cpd,
        'cp_item':cp_item,
        'bidder_oldest':bidder_oldest,
        'bidder_have': bidder_have,
        'itemList': itemList,
        'bookform': bookform,
        'formset': formset,
        'cp_page': "tab-active",
        'cp_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, 'comparePricePOItem/createComparePricePOItem.html',context)

#ตัดสิ่งที่มักพิมพ์ต่างกัน (ช่องว่าง เครื่องหมาย วรรณยุกต์ การันต์) และรวมตัวอักษรที่สับสนบ่อย ใช้เทียบชื่อใกล้เคียง
_SIMILAR_DROP = re.compile(r'[\s \-._,()/"\'่-๎็]')
#ตัวอักษรเสียงเดียวกันที่มักสะกดผิด ให้ถือเป็นตัวเดียวกัน (กลุ่มเดียวกับ THAI_SIMILAR_GROUPS ของช่องค้นหาสินค้า)
_SIMILAR_MAP = str.maketrans({c: g[0] for g in THAI_SIMILAR_GROUPS for c in g[1:]})

def _similar_fold(s):
    return _SIMILAR_DROP.sub('', (s or '').lower()).translate(_SIMILAR_MAP)

def _similar_score(q, text, threshold = 0, q_count = None, text_count = None):
    """ความใกล้เคียง 0-1 ของคำค้น q กับชื่อ (ทั้งคู่ผ่าน _similar_fold แล้ว)
    ใช้ช่วงของชื่อที่ยาวพอๆ กับคำค้นที่เหมือนที่สุด เพื่อให้หาเจอแม้ชื่อเต็มยาวกว่าคำที่พิมพ์มาก
    threshold: ถ้าได้คะแนนไม่ถึงค่านี้ ค่าที่คืนอาจต่ำกว่าคะแนนจริง (ข้ามการคำนวณที่ไม่มีทางถึง) คะแนนที่ถึงยังตรงเป๊ะ"""
    from difflib import SequenceMatcher
    if not q or not text:
        return 0
    if q in text:
        return 1
    n = len(q)
    if threshold and q_count is not None and text_count is not None:
        #ช่วงใดๆ ของชื่อมีตัวอักษรตรงกับคำค้นได้ไม่เกินจำนวนที่ตรงกันทั้งชื่อ -> คะแนนสูงสุดที่เป็นไปได้
        common = sum((q_count & text_count).values())
        if 2.0 * common / (n + min(max(1, n - 1), len(text))) < threshold:
            return 0
    best = 0
    floor = threshold - 1e-9 if threshold else 0  #ช่วงที่คะแนนสูงสุดยังไม่ถึง threshold ไม่ต้องคำนวณ
    sm = SequenceMatcher(None, autojunk = False)
    sm.set_seq2(q)
    for size in {max(1, n - 1), n, n + 1}:
        if size >= len(text):
            sm.set_seq1(text)
            best = max(best, sm.ratio())
            continue
        for i in range(0, len(text) - size + 1):
            sm.set_seq1(text[i:i + size])
            cut = max(best, floor)
            if sm.real_quick_ratio() <= cut or sm.quick_ratio() <= cut:
                continue
            best = max(best, sm.ratio())
            if best == 1:
                return 1
    return best

def _distributor_similar(term, exclude = (), limit = 10, threshold = 0.75):
    """ผู้จำหน่ายที่ชื่อ/รหัสใกล้เคียงคำค้น เรียงจากใกล้ที่สุด คืน [(Distributor, score)]"""
    from collections import Counter
    q = _similar_fold(term[:50])
    if len(q) < 3:
        return []
    q_count = Counter(q)
    exclude = set(exclude)
    scored = []
    for d_id, name, f_name, c_name, f_id, c_id in _distributor_fold_rows():
        if d_id in exclude:
            continue
        s = _similar_score(q, f_name, threshold, q_count, c_name)
        if s < 1:
            s = max(s, _similar_score(q, f_id, threshold, q_count, c_id))
        if s >= threshold:
            scored.append((d_id, name, s))
    scored.sort(key = lambda x: (-x[2], x[1]))
    scored = scored[:limit]
    objs = Distributor.objects.select_related('credit').in_bulk([x[0] for x in scored])
    return [(objs[d_id], s) for d_id, _, s in scored if d_id in objs]

_DISTRIBUTOR_FOLD_CACHE = {'at': 0, 'rows': []}
_DISTRIBUTOR_FOLD_TTL = 60  #วินาที: ร้านใหม่/ชื่อที่แก้ จะค้นแบบชื่อคล้ายเจอภายในเวลานี้ (ค้นแบบตรงตัวเจอทันที)

def _distributor_fold_rows():
    """[(id, name, ชื่อที่ fold แล้ว, Counter ชื่อ, id ที่ fold แล้ว, Counter id)] ของผู้จำหน่ายทั้งหมด
    เก็บไว้ในหน่วยความจำชั่วคราว ไม่ต้องดึงทั้งตารางและ fold ใหม่ทุกครั้งที่พิมพ์"""
    import time
    from collections import Counter
    now = time.monotonic()
    cache = _DISTRIBUTOR_FOLD_CACHE
    if not cache['rows'] or now - cache['at'] > _DISTRIBUTOR_FOLD_TTL:
        rows = []
        for d_id, name in Distributor.objects.values_list('id', 'name'):
            f_name, f_id = _similar_fold(name), _similar_fold(d_id)
            rows.append((d_id, name or '', f_name, Counter(f_name), f_id, Counter(f_id)))
        cache['rows'], cache['at'] = rows, now
    return cache['rows']

@login_required(login_url='signIn')
def autocompalteDistributor(request):
    #rich=1 (หน้าใบเปรียบเทียบราคา): ค้นหาได้หลายคำ ไม่สนขีด/ช่องว่าง เรียงที่ตรงที่สุดก่อน คลิกช่องว่างก็แสดงรายการ
    #คืน {value: "รหัส-ชื่อ" (รูปแบบเดิมที่หน้าเว็บใช้แยกรหัส), id, name, credit}
    if request.GET.get('rich'):
        from django.db.models import Case, When, Value, IntegerField
        from django.db.models.functions import Replace

        def _norm(s):
            return s.replace('-', '').replace(' ', '')

        term = request.GET.get('term', '').strip()[:50]  #จำกัดความยาว กัน fuzzy match ใช้ CPU มากเกิน
        qs = Distributor.objects.all()
        similar_conds = []  #เงื่อนไขแบบสะกดคล้าย (ส/ศ, ตัวสะกด, วรรณยุกต์) ใช้หาเพิ่มต่อท้ายผลที่ตรงตัว
        hl = []  #regex สำหรับไฮไลต์ในหน้าเว็บ
        norm_fields = {
            'id_n': Replace(Replace('id', Value('-'), Value('')), Value(' '), Value('')),
            'name_n': Replace(Replace('name', Value('-'), Value('')), Value(' '), Value('')),
        }
        if term:
            qs = qs.annotate(**norm_fields)
            for t in term.split():
                tn = _norm(t)
                cond = Q(id__icontains = t) | Q(name__icontains = t)
                if tn:
                    cond |= Q(id_n__icontains = tn) | Q(name_n__icontains = tn)
                qs = qs.filter(cond)
                pattern = thai_similar_pattern(t)
                similar_conds.append((cond | Q(name__iregex = pattern)) if pattern else cond)
                hl.append(pattern or re.escape(t))
            if not any(thai_similar_pattern(t) for t in term.split()):
                similar_conds = []
            qs = qs.annotate(rank = Case(
                When(id__iexact = term, then = Value(0)),
                When(id__istartswith = term, then = Value(1)),
                When(name__istartswith = term, then = Value(2)),
                default = Value(3),
                output_field = IntegerField(),
            )).order_by('rank', 'name')
        else:
            qs = qs.order_by('name')

        LIMIT = 30
        found = list(qs.select_related('credit')[:LIMIT])
        def _row(d, fuzzy = False):
            r = {
                'value': '%s-%s' % (d.id, d.name or ''),
                'id': d.id,
                'name': d.name or '',
                'credit': str(d.credit) if d.credit_id else '',
                'hl': hl,
            }
            if fuzzy:
                r['fuzzy'] = True  #หน้าเว็บแสดงป้าย "ชื่อคล้าย"
            return r
        data = [_row(d) for d in found]
        found_ids = {d.id for d in found}

        #ชื่อสะกดคล้าย (กฎเดียวกับช่องค้นหาสินค้า): เช่น "สต็อก" เจอ "สต๊อค", "ศรี" เจอ "สรี"
        if similar_conds and len(found) < LIMIT:
            sq = Distributor.objects.annotate(**norm_fields).exclude(id__in = list(found_ids))
            for c in similar_conds:
                sq = sq.filter(c)
            more = list(sq.select_related('credit').order_by('name')[:LIMIT - len(found)])
            data += [_row(d, True) for d in more]
            found_ids |= {d.id for d in more}

        #ชื่อใกล้เคียง: ต่อท้ายผลที่ตรงตัว เมื่อพิมพ์ผิด/สะกดต่างเล็กน้อย เช่น "กลาส" เจอ "กล๊าส", "พาณิช" เจอ "พานิช"
        if term and len(data) < LIMIT:
            for d, score in _distributor_similar(term, exclude = found_ids, limit = LIMIT - len(data)):
                data.append(_row(d, True))
        return JsonResponse(data, safe=False)

    titles = list()
    if 'term' in request.GET:
        term = request.GET.get('term')
        qs = Distributor.objects.filter(Q(id__icontains = term) | Q(name__icontains = term))[:15]
        titles = list()
        for obj in qs:
            titles.append(obj.id +"-"+ obj.name)
    return JsonResponse(titles, safe=False)

def latest_distributor_term(distributor_id, field):
    """ค่า credit / vat_type ล่าสุดที่เคยบันทึกกับผู้จำหน่ายนี้ ในใบเปรียบเทียบราคา (ร้านที่เสนอราคา) หรือใบสั่งซื้อ
    ไม่นับใบที่ยกเลิก เลือกใบที่วันที่ล่าสุด (วันเท่ากันเอาใบสั่งซื้อ เพราะเป็นข้อมูลที่ตกลงกันแล้ว) ไม่เคยบันทึกคืน None"""
    not_null = {field + '__isnull': False}
    po = (PurchaseOrder.objects.filter(distributor_id = distributor_id, is_cancel = False, **not_null)
          .order_by('-created', '-id').values('created', field + '_id').first())
    cpd = (ComparisonPriceDistributor.objects.filter(distributor_id = distributor_id, cp__is_cancel = False, **not_null)
           .order_by('-created', '-id').values('created', field + '_id').first())
    found = [r for r in (po, cpd) if r]
    if not found:
        return None
    #max คืนตัวแรกเมื่อวันเท่ากัน (po อยู่ก่อน)
    latest = max(found, key = lambda r: r['created'] or date.min)
    return latest[field + '_id']

def searchDataDistributor(request):
    if 'id_distributor' in request.GET:
        id = request.GET.get('id_distributor')
        qs = Distributor.objects.get(id = id)

    #ไม่ได้ตั้งเครดิต / ชนิดภาษีไว้ที่ผู้จำหน่าย (NULL) ใช้ค่าล่าสุดที่เคยบันทึกในใบเปรียบเทียบราคา / ใบสั่งซื้อแทน
    #ไม่เคยบันทึกเลยส่ง null กลับไป (หน้าเว็บล้างช่องเครดิต / คงชนิดภาษีเดิม)
    credit = qs.credit_id if qs.credit_id is not None else latest_distributor_term(qs.id, 'credit')
    vat_type = qs.vat_type_id if qs.vat_type_id is not None else latest_distributor_term(qs.id, 'vat_type')

    data = {
        'credit': credit,
        'vat_type': vat_type,
        #ใช้แสดงผู้จำหน่ายที่หัวเอกสารหน้าแก้ไขใบสั่งซื้อ (editPOItem)
        'id': qs.id,
        'prefix': str(qs.prefix) if qs.prefix else '',
        'name': qs.name or '',
        'address': qs.address or '',
        'tel': qs.tel or '',
    }
    return JsonResponse(data)

def getRateDistributor(request):
    if 'id_distributor' in request.GET:
        id = request.GET.get('id_distributor')
        company_code = request.GET.get('company_code')

        rate_counsel = RateDistributor.objects.filter(~Q(counsel = ""), distributor = id, counsel__isnull = False, po__branch_company__code = company_code).values('counsel','organizer_user__first_name','organizer_user__last_name','organizer_update').order_by('-id')[:5]
        #นับเฉพาะรายการที่คำนวนคะแนนรวมแล้ว (total_rate คำนวนตอนรับของ) ให้ตรงกับค่าเฉลี่ย avg_total_rate
        num_grade_all = RateDistributor.objects.filter(distributor = id, po__branch_company__code = company_code, total_rate__isnull = False).count()
        ratings = RateDistributor.objects.filter(distributor = id, po__branch_company__code = company_code).aggregate(avg_total_rate = Avg('total_rate'),  avg_price_rate = Avg('price_rate'), avg_quantity_rate = Avg('quantity_rate'), avg_duration_rate = Avg('duration_rate'), avg_service_rate = Avg('service_rate'), avg_safety_rate = Avg('safety_rate'))

    data = {
        'rate_counsel':list(rate_counsel),
        'ratings':ratings,
        'num_grade_all':num_grade_all,
    }
    return JsonResponse(data)

def setDataDistributor(request):
    if 'id_distributor' in request.GET:
        id = request.GET.get('id_distributor')
        qs = Distributor.objects.get(id = id)
        val = qs.id + "-" + qs.name
    data = {
        'val': val,
    }
    return JsonResponse(data)

@login_required(login_url='signIn')
def editComparePricePOItemFromPR(request, cp_id , cpd_id):
    active = request.session.get('company_code', 'ALL')
    data = get_cpd_of_cp(cp_id, cpd_id)
    cp = data.cp
    forbidden = cp_edit_forbidden(request.user, cp)
    if forbidden:
        return forbidden

    #ดึง item ที่ทำใบ po แล้ว
    #itemList = RequisitionItem.objects.filter(requisit__purchase_requisition_id__isnull = False, is_receive = False, product__isnull = False)
    #เปลี่ยนให้ดึงสินค้าเฉพาะที่ตัดมาจากใบขอซื้อแล้วเท่านั้น 14-09-2022
    itemList = ComparisonPriceItem.objects.values('item__id','item__product__id','item__product_name', 'item__requisit__pr_ref_no', 'quantity', 'item__product__unit__id', 'unit__id').filter(cp = cp_id)

    #company = BaseBranchCompany.objects.get(code = request.session.get('company_code', 'ALL'))
    #distributorList = Distributor.objects.filter(affiliated = company.affiliated)
    #distributorList = Distributor.objects.all().values('id','name','credit__id','vat_type__id')

    if request.method == "POST":
        formset = CPitemInlineFormset(request.POST, request.FILES, instance=data)
        bookform = CPDModelForm(request.POST, request.FILES, instance=data)

        if formset.is_valid() and bookform.is_valid():
            #เลือกสินค้าได้เฉพาะรายการที่อยู่ในใบเปรียบเทียบราคานี้ (itemList)
            if formset_has_item_outside(formset, cp_item_ids(cp.id)):
                return item_outside_response()
            # save ราคาใบ po
            book = bookform.save(commit=False)
            #ไม่เชื่อค่า cp จาก form (hidden input) ผูกกับใบตาม URL ที่ตรวจสิทธิแล้ว
            book.cp = cp
            if not book.discount:
                book.discount = 0.00
            if not book.freight:
                book.freight = 0.00
            book.save()

            # save po item
            instances = formset.save(commit=False)
            for instance in instances:
                instance.bidder = book
                instance.cp = cp_id
                instance.save()
                #ตัดสินค้าหน้า PR
                try:
                    r_item = RequisitionItem.objects.get(id = instance.item.id)
                    #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
                    sum_po_cp = calculateSumQuantityCPAndPOItem(instance.item)
                    remain = r_item.quantity_pr - sum_po_cp

                    r_item.quantity_used = sum_po_cp

                    if remain <= 0:
                        r_item.is_used = True
                        r_item.save()
                    else:
                        r_item.is_used = False
                        r_item.save()
                    
                    #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                    checkRequisitionItemAllUsed(r_item.requisit)

                except RequisitionItem.DoesNotExist:
                    pass
            for obj in formset.deleted_objects:
                try:
                    d_item = RequisitionItem.objects.get(id = obj.item.id)
                    d_item.quantity_used = calculateSumQuantityCPAndPOItem(obj.item) - obj.quantity
                    d_item.is_used = False
                    d_item.save()

                    #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                    checkRequisitionItemAllUsed(d_item.requisit)
                except RequisitionItem.DoesNotExist:
                    pass
                obj.delete()
            formset.save_m2m()
            return redirect('createComparePricePOItem', cp_id = cp_id, isReApprove = 'False')
    else:
        bookform = CPDModelForm(instance=data)
        formset = CPitemInlineFormset(instance=data)

    cpd = ComparisonPriceDistributor.objects.filter(cp = cp_id)
    cp_item = ComparisonPriceItem.objects.filter(cp = cp_id)

    #'distributorList': distributorList,
    context = {
        'link_cp_id' : cp_id,
        'link_cpd_id' : cpd_id,
        'cpd':cpd,
        'cp_item':cp_item,
        'itemList':itemList,
        'bookform': bookform,
        'formset': formset,
        'cp_page': "tab-active",
        'cp_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, 'comparePricePOItem/editComparePricePOItemFromPR.html',context)

@login_required(login_url='signIn')
def editComparePricePOItem(request, cp_id , cpd_id):
    active = request.session.get('company_code', 'ALL')
    data = get_cpd_of_cp(cp_id, cpd_id)
    cp = data.cp
    forbidden = cp_edit_forbidden(request.user, cp)
    if forbidden:
        return forbidden

    #ดึง item ที่ทำใบ po แล้ว
    #itemList = RequisitionItem.objects.filter(requisit__purchase_requisition_id__isnull = False, is_receive = False, product__isnull = False)
    #เปลี่ยนให้ดึงสินค้าเฉพาะที่ตัดมาจากใบขอซื้อแล้วเท่านั้น 14-09-2022
    itemList = ComparisonPriceItem.objects.values('item__id','item__product__id','item__product_name', 'item__requisit__pr_ref_no', 'item__quantity_pr', 'item__product__unit__id').filter(cp = cp_id)
    #
    company = BaseBranchCompany.objects.get(code = request.session.get('company_code', 'ALL'))
    #distributorList = Distributor.objects.filter(affiliated = company.affiliated)
    #distributorList = Distributor.objects.all().values('id','name','credit__id','vat_type__id')

    numDistributor = ComparisonPriceDistributor.objects.filter(cp = cp_id).count()
    if request.method == "POST":
        formset = CPitemInlineFormset(request.POST, request.FILES, instance=data)
        bookform = CPDModelForm(request.POST, request.FILES, instance=data)

        if formset.is_valid() and bookform.is_valid():
            #เลือกสินค้าได้เฉพาะรายการที่อยู่ในใบเปรียบเทียบราคานี้ (itemList)
            if formset_has_item_outside(formset, cp_item_ids(cp.id)):
                return item_outside_response()
            # save ราคาใบ po
            book = bookform.save(commit=False)
            #ไม่เชื่อค่า cp จาก form (hidden input) ผูกกับใบตาม URL ที่ตรวจสิทธิแล้ว
            book.cp = cp
            if not book.discount:
                book.discount = 0.00
            book.save()

            # save po item
            instances = formset.save(commit=False)
            for instance in instances:
                instance.bidder = book 
                instance.cp = cp_id
                instance.save()
                #ตัดสินค้าหน้า PR
                try:
                    r_item = RequisitionItem.objects.get(id = instance.item.id)
                    #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
                    sum_po_cp = calculateSumQuantityCPAndPOItem(instance.item)
                    remain = r_item.quantity_pr - sum_po_cp
                    r_item.quantity_used = sum_po_cp

                    if remain <= 0:
                        r_item.is_used = True
                        r_item.save()
                        #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                        check_item = RequisitionItem.objects.filter(requisit = r_item.requisit, is_used = False).distinct()
                        if not check_item:
                            try:
                                pr = PurchaseRequisition.objects.get(requisition = r_item.requisit)
                                pr.is_complete = True
                                pr.save()
                            except:
                                pass
                    else:
                        r_item.is_used = False
                        r_item.save()
                        pr = PurchaseRequisition.objects.get(requisition = r_item.requisit)
                        pr.is_complete = False
                        pr.save()
                        
                except RequisitionItem.DoesNotExist:
                    pass

            for obj in formset.deleted_objects:
                try:
                    d_item = RequisitionItem.objects.get(id = obj.item.id)
                    d_item.quantity_used = calculateSumQuantityCPAndPOItem(obj.item) - obj.quantity
                    d_item.is_used = False
                    d_item.save()
                    #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                    check_item = RequisitionItem.objects.filter(requisit = d_item.requisit, is_used = False).distinct()
                    if check_item:
                        try:
                            pr = PurchaseRequisition.objects.get(requisition = d_item.requisit)
                            pr.is_complete = False
                            pr.save()
                        except:
                            pass
                except RequisitionItem.DoesNotExist:
                    pass   
                obj.delete()
            formset.save_m2m()
            return redirect('createComparePricePOItem',cp_id = cp_id, isReApprove = 'False')
    else:
        bookform = CPDModelForm(instance=data)
        formset = CPitemInlineFormset(instance=data)

    cpd = ComparisonPriceDistributor.objects.filter(cp = cp_id)
    cp_item = ComparisonPriceItem.objects.filter(cp = cp_id)

    #'distributorList': distributorList,
    context = {
        'link_cp_id' : cp_id,
        'link_cpd_id' : cpd_id,
        'cpd':cpd,
        'cp_item':cp_item,
        'itemList':itemList,
        'bookform': bookform,
        'formset': formset,
        'cp_page': "tab-active",
        'cp_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, 'comparePricePOItem/editComparePricePOItem.html',context)

@login_required(login_url='signIn')
@require_http_methods(["POST"])
def removeComparePriceDistributor(request, cp_id, cpd_id):
    """ลบผู้จำหน่ายออกจากใบเปรียบเทียบราคา รับเฉพาะ POST (มี CSRF) และเฉพาะผู้ที่แก้ไขใบได้ (cp_edit_forbidden)"""
    cpd = get_cpd_of_cp(cp_id, cpd_id)
    cp = cpd.cp
    forbidden = cp_edit_forbidden(request.user, cp)
    if forbidden:
        return forbidden

    numDistributor = ComparisonPriceDistributor.objects.filter(cp = cp_id).count()
    #ลบ item ใน PurchaseOrder ด้วย
    items = ComparisonPriceItem.objects.filter(bidder = cpd)
    if numDistributor == 1:
        if cp.is_re_approve:
            messages.warning(request, "ไม่สามารถลบรายการได้ เนื่องจากเป็นใบเปรียบเทียบราคาฉบับแก้ไข\nกรุณายกเลิกรายการพร้อมใส่เหตุผลการยกเลิก")
            redirect('createComparePricePOItem', cp_id = cp_id, isReApprove = 'False')
        else:
            for obj in items:
                try:
                    d_item = RequisitionItem.objects.get(id = obj.item.id)
                    #คำนวนหาจำนวนสินค้าในใบเปรียบเทียบและใบสั่งซื้อที่ทำไปแล้ว 24-09-2022
                    cp_sum_quantity = calculateSumQuantityCPItem(obj.item, cp_id)
                    sum_po_cp = calculateSumQuantityCPAndPOItem(obj.item)
                    remain = d_item.quantity_pr - (sum_po_cp - cp_sum_quantity)

                    if remain <= 0:
                        d_item.is_used = True
                        d_item.save()
                    else:
                        d_item.is_used = False
                        d_item.save()

                    #เช็คว่าดึงรายการในใบขอเบิกไปใช้หมดหรือยัง
                    check_item = RequisitionItem.objects.filter(requisit = d_item.requisit, is_used = False).distinct()
                    if check_item:
                        try:
                            pr = PurchaseRequisition.objects.get(requisition = d_item.requisit)
                            pr.is_complete = False
                            pr.save()
                        except:
                            pass
                except RequisitionItem.DoesNotExist:
                    pass

            items.delete()
            #ลบ PurchaseOrder ทีหลัง
            cpd.delete()
    else:
        items.delete()
        #ลบ PurchaseOrder ทีหลัง
        cpd.delete()

    return redirect('createComparePricePOItem', cp_id = cp_id, isReApprove = 'False')

#สิทธิตรวจสอบ/อนุมัติใบเปรียบเทียบราคาตามช่วงยอดเงิน (ใบที่ไม่ได้เลือกประเภทใบเปรียบเทียบ)
CP_AMOUNT_PERMISSION_CODENAMES = ['CAECP1','CAECP2','CAECP3','CAECP4','CAECP5','CAECP6',
                                  'CAACP1','CAACP2','CAACP3','CAACP4','CAACP5','CAACP6']

def cp_amount_min_for_approve():
    """ยอดเงินต่ำสุดที่มีสิทธิตรวจสอบ/อนุมัติใบเปรียบเทียบราคา (ap_amount_min ต่ำสุดของ CAECP*/CAACP*)
    ใบที่ยอดต่ำกว่านี้ไม่มีผู้ตรวจสอบ/ผู้อนุมัติให้เลือก และไม่ขึ้นในรายการรออนุมัติ คืน None ถ้าไม่ได้ตั้งไว้"""
    return BasePermission.objects.filter(
        codename__in = CP_AMOUNT_PERMISSION_CODENAMES, ap_amount_min__isnull = False,
    ).aggregate(m = Min('ap_amount_min'))['m']

def format_baht(amount):
    #จำนวนเต็มแสดงไม่มีทศนิยม (5,001) ถ้ามีเศษสตางค์แสดง 2 ตำแหน่ง
    text = '{:,.2f}'.format(Decimal(amount))
    return text[:-3] if text.endswith('.00') else text

def cp_amount_under_min_message(amount, amount_min):
    #ข้อความเดียวกับฝั่ง JS (printComparePricePO.html cpAmountUnderMinMessage)
    return 'ยอดเงินของร้านที่เลือก {} บาท ไม่ถึงเกณฑ์สิทธิอนุมัติใบเปรียบเทียบราคา (ตั้งแต่ {} บาทขึ้นไป)'.format(
        format_baht(amount), format_baht(amount_min))

def check_cp_amount_reach_approve(form, cp):
    """บันทึกและส่งอนุมัติใบเปรียบเทียบ: ยอดของร้านที่เลือกต้องถึงเกณฑ์สิทธิอนุมัติ (cp_amount_min_for_approve)
    ใบที่เลือกประเภทใบเปรียบเทียบ (น้ำมันดีเซล/ยุทธภัณฑ์) ใช้สิทธิที่ไม่ขึ้นกับยอดเงิน ไม่เช็ค
    เรียกหลัง form.is_valid() แล้ว ไม่ผ่านจะใส่ error ที่ช่อง select_bidder และคืน False"""
    select_bidder = form.cleaned_data.get('select_bidder')
    if select_bidder is None or form.cleaned_data.get('cm_type') is not None:
        return True
    amount_min = cp_amount_min_for_approve()
    bidder = ComparisonPriceDistributor.objects.filter(cp = cp, distributor = select_bidder).first()
    if amount_min is None or bidder is None or bidder.amount is None or bidder.amount >= amount_min:
        return True
    form.add_error('select_bidder', cp_amount_under_min_message(bidder.amount, amount_min))
    return False

@login_required(login_url='signIn')
def printComparePricePO(request, cp_id):
    cp = get_object_or_404(ComparisonPrice, id=cp_id)
    #ใบที่ตรวจสอบ/อนุมัติแล้ว เปลี่ยนร้านค้าที่เลือก (select_bidder) ไม่ได้ ต้องขอเปลี่ยนแปลงรายละเอียดรายการก่อน
    forbidden = cp_edit_forbidden(request.user, cp)
    if forbidden:
        return forbidden

    active = request.session.get('company_code', 'ALL')
    bc = BaseBranchCompany.objects.get(code = active)

    try:
        bidder_oldest = ComparisonPriceDistributor.objects.filter(cp = cp_id).order_by('id').first()
        items_oldest = ComparisonPriceItem.objects.filter(bidder = bidder_oldest.id)
    except (ComparisonPriceDistributor.DoesNotExist, ComparisonPriceItem.DoesNotExist, AttributeError):
        items_oldest = None

    pr_ref_no = ""
    new_pr_id = dict()
    if items_oldest:
        for obj in items_oldest:
            if obj.item.requisit.purchase_requisition_id not in new_pr_id:
                new_pr_id[obj.item.requisit.purchase_requisition_id] = obj

    new_pr = dict()
    for id in new_pr_id:
        try:
            pr = PurchaseRequisition.objects.get(id = id)
            pr_ref_no += pr.ref_no + ", "
            new_pr[pr] = pr
        except PurchaseRequisition.DoesNotExist:
            pass 

    form = CPSelectBidderForm(instance=cp)
    if request.method == 'POST':
        #บันทึกแบบร่าง ไม่บังคับกรอกร้านค้า/ผู้ตรวจสอบ/ผู้อนุมัติ และยังไม่ส่งไปหาผู้อนุมัติ
        #ใบที่ยังรอตรวจสอบเท่านั้นที่มาถึงตรงนี้ได้ (ตรวจใน cp_edit_forbidden)
        isDraft = 'btnSaveDraft' in request.POST
        form = CPSelectBidderForm(request.POST, instance=cp)
        if isDraft:
            relax_required_for_draft(form)
        #บันทึกและส่งอนุมัติ: ยอดของร้านที่เลือกต้องถึงเกณฑ์สิทธิอนุมัติใบเปรียบเทียบ
        if form.is_valid() and (isDraft or check_cp_amount_reach_approve(form, cp)):
            f_cp = form.save(commit=False)
            f_cp.is_draft = isDraft
            #ใบที่ยกเลิกแล้วซึ่งขอเปลี่ยนแปลงรายละเอียดรายการ (requestCPReApprove) กลับเป็นรายการปกติตอนส่งอนุมัติ
            #บันทึกแบบร่างยังคงสถานะยกเลิกไว้ เหมือนใบสั่งซื้อ (editPOItem)
            if not isDraft and f_cp.is_re_approve and f_cp.is_cancel:
                f_cp.is_cancel = False
                f_cp.cancel_reason = None
            f_cp.save()

            #เปลี่ยนทุกร้านค้าให้ไม่เลือกก่อน
            all_bidder = ComparisonPriceDistributor.objects.filter(cp = f_cp)
            for bd in all_bidder:
                bd.is_select = False
                bd.save()

            #set ร้านค้าที่เลือก
            select_bidder = ComparisonPriceDistributor.objects.filter(cp = f_cp, distributor = f_cp.select_bidder).first() if f_cp.select_bidder else None
            if select_bidder:
                select_bidder.is_select = True
                #save
                select_bidder.save()

            #เก็บวันที่เลือกร้านครั้งแรก (เฉพาะตอนส่งอนุมัติ)
            if not isDraft and f_cp.select_bidder and f_cp.select_bidder_update is None:
                f_cp.select_bidder_update = datetime.datetime.now()

            #หาว่าเป็นใบเปรียบเทียบ(ยอดเกิน 200,000) แบบอนุมัติ 2 คนหรือไม่ ถ้าเป็นให้ set special_approver_status เป็นรอดำเนินการ
            #คำนวณทุกครั้งรวมถึงบันทึกแบบร่าง เพราะร้านที่เลือกอาจเปลี่ยน
            isSpecialCP = is_special_approver_cp(cp.id)
            if isSpecialCP:
                f_cp.special_approver_status_id = 1
                if not f_cp.special_approver_user_id:
                    f_cp.special_approver_user = sole_special_approver(f_cp)
                f_cp.is_special_approve_cm = True
            else:
                f_cp.special_approver_status_id = 4
                f_cp.is_special_approve_cm = False
            #save
            f_cp.save()
            #ฉบับแก้ไข "บันทึกและส่งอนุมัติพร้อมแก้ใบสั่งซื้อ": ขอเปลี่ยนแปลง + ดึงข้อมูล + ส่งอนุมัติตามใบเปรียบเทียบ ให้ทุกใบสั่งซื้อที่ผูกอยู่
            if not isDraft and 'btnSaveAndSendWithPO' in request.POST and f_cp.is_re_approve:
                with transaction.atomic():
                    done, skipped = revise_pos_follow_cp(request.user, f_cp)
                for ref, reason in skipped:
                    messages.warning(request, 'ไม่ได้แก้ใบสั่งซื้อ ' + str(ref) + ': ' + reason)
                #ไปหน้าแก้ไขใบสั่งซื้อ (แบบร่าง) ให้ตรวจ/แก้เพิ่ม แล้วกดบันทึกและส่งอนุมัติเอง
                if done:
                    messages.success(request, 'ส่งอนุมัติใบเปรียบเทียบราคา ' + str(f_cp.ref_no) + ' แล้ว และดึงข้อมูลมาที่ใบสั่งซื้อ '
                                     + ', '.join(p.ref_no for p in done)
                                     + ' แล้ว กรุณาตรวจสอบ/แก้ไข แล้วกดบันทึกและส่งอนุมัติ (ใบสั่งซื้อจะอนุมัติตามเมื่อใบเปรียบเทียบอนุมัติครบ)')
                    return redirect('editPOItem', po_id = done[0].id, isFromPR = 'False', isReApprove = 'True')
            #กลับไปหน้ารายการ แล้วเลื่อนไปที่แถวของใบนี้ (แบบร่าง → แท็ปแบบร่าง / ส่งอนุมัติ → กำลังดำเนินการ)
            return redirect_list_focus('viewComparePricePO', f_cp, request)

    #ordering เรียงตามราคา แต่ต้อง tie-break ด้วย bidder id (ลำดับที่คีย์ร้านค้า) ให้ทั้ง 2 queryset
    #ให้ลำดับร้านค้าตรงกันเสมอ ไม่งั้นตอนที่ amount/total_after_discount เท่ากัน คอลัมน์ร้านค้ากับ
    #ช่องราคาสินค้าในตารางจะสลับกัน
    bidder = ComparisonPriceDistributor.objects.filter(cp = cp_id).order_by('amount', 'total_after_discount', 'id')
    itemName = ComparisonPriceItem.objects.filter(cp = cp_id).order_by('bidder__amount', 'bidder__total_after_discount', 'bidder__id', 'id')

    baseSparesType = BaseSparesType.objects.all()

    #ใช้แสดงช่องผู้อนุมัติ 2 เมื่อร้านที่เลือกมียอดอยู่ในช่วงสิทธิ CASCP (เหมือน is_special_approver_cp)
    cascp = BasePermission.objects.filter(codename = 'CASCP').first()
    cascp_info = {
        'min': str(cascp.ap_amount_min) if cascp and cascp.ap_amount_min is not None else None,
        'max': str(cascp.ap_amount_max) if cascp and cascp.ap_amount_max is not None else None,
    }
    special_approver_users = cp_special_approver_users(cp)
    #ยอดต่ำสุดที่มีสิทธิอนุมัติใบเปรียบเทียบ ใช้แจ้งเตือนเมื่อร้านที่เลือกยอดไม่ถึง (check_cp_amount_reach_approve)
    cp_amount_min = cp_amount_min_for_approve()
    #ฉบับแก้ไขที่มีใบสั่งซื้อผูกอยู่: ปุ่ม "บันทึกและส่งอนุมัติพร้อมแก้ใบสั่งซื้อ" และรายการใบที่จะแก้/ข้าม
    linkedPOs = []
    if cp.is_re_approve:
        linkedPOs = [{'po': p, 'skip_reason': po_follow_cp_skip_reason(request.user, p)} for p in cp_linked_active_pos(cp)]

    context = {
        'cp':cp,
        'cascp_info': cascp_info,
        'cp_approve_min': str(cp_amount_min) if cp_amount_min is not None else None,
        'special_approver_users': special_approver_users,
        'linkedPOs': linkedPOs,
        'canSendWithPO': any(lp['skip_reason'] is None for lp in linkedPOs),
        'bidder' : bidder,
        'items_oldest' : items_oldest,
        'itemName':itemName,
        'pr_ref_no': pr_ref_no,
        'new_pr': new_pr,
        'form':form,
        'baseSparesType' : baseSparesType,
        'bc':bc,
        'cp_page': "tab-active",
        'cp_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, 'comparePricePO/printComparePricePO.html',context)

#หน้าเลือกร้านค้า (printComparePricePO) โหลดหน้านี้ใน iframe เพื่อปริ้น อนุญาตเฉพาะเว็บเดียวกัน
@xframe_options_sameorigin
def showComparePricePO(request, cp_id, mode):
    active = request.session.get('company_code', 'ALL')
    try:
        bidder_oldest = ComparisonPriceDistributor.objects.filter(cp = cp_id).order_by('id').first()
        items_oldest = ComparisonPriceItem.objects.filter(bidder = bidder_oldest.id)
    except (ComparisonPriceDistributor.DoesNotExist, ComparisonPriceItem.DoesNotExist, AttributeError):
        items_oldest = None

    cp = ComparisonPrice.objects.get(id=cp_id)
    bc = BaseBranchCompany.objects.get(code = cp.branch_company)

    baseSparesType = BaseSparesType.objects.all()

    #ordering เรียงตามราคา แต่ต้อง tie-break ด้วย bidder id (ลำดับที่คีย์ร้านค้า) ให้ทั้ง 2 queryset
    #ให้ลำดับร้านค้าตรงกันเสมอ ไม่งั้นตอนที่ amount/total_after_discount เท่ากัน คอลัมน์ร้านค้ากับ
    #ช่องราคาสินค้าในตารางจะสลับกัน
    bidder = ComparisonPriceDistributor.objects.filter(cp = cp_id).order_by('amount', 'total_after_discount', 'id')
    itemName = ComparisonPriceItem.objects.filter(cp = cp_id).order_by('bidder__amount', 'bidder__total_after_discount', 'bidder__id', 'id')

    #หาว่าเป็นใบเปรียบเทียบ(ยอดเกิน 200,000) แบบอนุมัติ 2 คนหรือไม่
    isSpecialCP = is_special_approver_cp(cp_id)

    pr_ref_no = ""
    new_pr_id = dict()
    if items_oldest:
        for obj in items_oldest:
            if obj.item.requisit.purchase_requisition_id not in new_pr_id:
                new_pr_id[obj.item.requisit.purchase_requisition_id] = obj
    
    new_pr = dict()
    for id in new_pr_id:
        try:
            pr = PurchaseRequisition.objects.get(id = id)
            pr_ref_no += pr.ref_no + ", "
            new_pr[pr] = pr
        except PurchaseRequisition.DoesNotExist:
            pass

    #ถ้า user login เป็นจัดซื้อ
    isPurchasing = is_purchasing(request.user)

    form = ComparisonPriceAddressCompanyForm(instance=cp)
    if request.method == 'POST' and 'btnformCPa' in request.POST:
        form = ComparisonPriceAddressCompanyForm(request.POST, request.FILES, instance=cp)
        if form.is_valid():
            form.save()
            return redirect('showComparePricePO', cp_id = cp_id , mode = mode)
        
    cancel_form = CPCancelForm(instance=cp)
    if request.method == 'POST' and 'btnformCancelCP' in request.POST:
        if not can_cancel_cp(request.user, cp):
            return HttpResponseForbidden('ไม่มีสิทธิขอยกเลิกใบเปรียบเทียบราคานี้')
        cancel_form = CPCancelForm(request.POST, instance=cp)
        if cancel_form.is_valid():
            cc = cancel_form.save(commit=False)
            if cc.cancel_reason is not None:
                with transaction.atomic():
                    #ล็อกแถวใบเปรียบเทียบก่อน (ลำดับ CP -> PO) แล้วแก้เฉพาะช่องยกเลิกบนแถวล่าสุด
                    #ไม่ save instance ที่โหลดไว้ก่อน ซึ่งอาจเขียนทับสถานะอนุมัติที่คนอื่นเพิ่งบันทึก
                    locked_cp = ComparisonPrice.objects.select_for_update().get(id = cp.id)
                    locked_cp.cancel_reason = cc.cancel_reason
                    locked_cp.is_cancel = True
                    locked_cp.save()
                    settle_waiting_pos(locked_cp)
                #rePOItemIsUse(po_id)#หากยกเลิกรายการ เช็ค item และนำใบขอซื้อกลับมาทำใหม่
            return redirect('showComparePricePO', cp_id = cp_id , mode = mode)

    page = CPPageMode(mode)
    show = CPShowMode(mode)
    context = {
            'cp':cp,
            'bidder' : bidder,
            'items_oldest' : items_oldest,
            'itemName':itemName,
            'baseSparesType':baseSparesType,
            'pr_ref_no': pr_ref_no,
            'new_pr': new_pr,
            'isPurchasing':isPurchasing,
            'canRequestReApprove':can_request_cp_re_approve(request.user, cp),
            'canCancel':can_cancel_cp(request.user, cp),
            'isSpecialCP':isSpecialCP,
            'form':form,
            'cancel_form':cancel_form,
            'activePOs':PurchaseOrder.objects.filter(cp=cp, is_cancel=False),
            'bc':bc,
            page: "tab-active",
            show: "show",
            active :"active show",
			"disableTab":"disableTab",
			"colorNav":"disableNav"
    }
    return render(request, 'comparePricePO/showComparePricePO.html',context)

def set_readonly_po_item_and_price(formset, price_form):
    """ตั้งค่า readonly ให้ช่องรายการสินค้าและช่องราคาของใบสั่งซื้อ (ที่ตัดมาจากใบเปรียบเทียบราคา)"""
    lock_widgets = []
    for field_name in ('total_price', 'discount', 'total_after_discount', 'freight', 'vat', 'amount'):
        if field_name in price_form.fields:
            lock_widgets.append(price_form.fields[field_name].widget)
    for item_form in formset.forms:
        lock_widgets += [field.widget for field in item_form.fields.values()]
    for widget in lock_widgets:
        widget.attrs['readonly'] = 'readonly'
        widget.attrs['class'] = (widget.attrs.get('class', '') + ' lock-po-item').strip()

def lock_vat_type_po(form):
    """ล็อกชนิดภาษีของใบสั่งซื้อที่ตัดมาจากใบเปรียบเทียบราคา (disabled: ไม่รับค่าที่ส่งมา ใช้ค่าเดิมของใบ)"""
    if 'vat_type' in form.fields:
        form.fields['vat_type'].disabled = True
        form.fields['vat_type'].widget.attrs['class'] = (form.fields['vat_type'].widget.attrs.get('class', '') + ' lock-po-item').strip()

def lock_cp_header_po(form):
    """ล็อกเครดิต ที่อยู่บริษัท และผู้อนุมัติของใบสั่งซื้อที่ตัดมาจากใบเปรียบเทียบราคา (disabled: ไม่รับค่าที่ส่งมา ใช้ค่าเดิมของใบ)
    ค่ามาจากใบเปรียบเทียบ (ร้านที่เลือก/หัวใบ/ผู้อนุมัติคนสุดท้าย) เปลี่ยนได้ทางปุ่มดึงข้อมูลจากใบเปรียบเทียบราคาเท่านั้น"""
    for name in ('credit', 'address_company', 'approver_user'):
        if name in form.fields:
            form.fields[name].disabled = True
            form.fields[name].widget.attrs['class'] = (form.fields[name].widget.attrs.get('class', '') + ' lock-po-item').strip()
            form.fields[name].widget.attrs['title'] = 'ข้อมูลมาจากใบเปรียบเทียบราคา เปลี่ยนไม่ได้'

def lock_distributor_po(form):
    """ล็อกผู้จำหน่ายของใบสั่งซื้อที่ตัดมาจากใบเปรียบเทียบราคา (disabled: ไม่รับค่าที่ส่งมา ใช้ค่าเดิมของใบ)"""
    if 'distributor' in form.fields:
        form.fields['distributor'].disabled = True

def auto_approve_po_from_cp(po, cp):
    """อนุมัติใบสั่งซื้ออัตโนมัติ ถ้าใบเปรียบเทียบราคาอนุมัติแล้ว และใบสั่งซื้อมียอดเงินมากกว่า 0"""
    if cp.is_draft:
        return False
    cp_approver_status_id = cp.special_approver_status_id if cp.is_special_approve_cm else cp.approver_status_id
    if cp_approver_status_id == 2 and po.amount and po.amount > 0:
        po.approver_status_id = 2
        po.approver_update = timezone.now()
        return True
    return False

def copy_cp_price_and_items_to_po(po, cp):
    """คัดลอกราคาและรายการสินค้าของร้านที่เลือกในใบเปรียบเทียบราคามาใส่ใบสั่งซื้อ (แก้ไม่ได้ใน editPOItem)"""
    cpd = ComparisonPriceDistributor.objects.get(cp = cp, distributor = cp.select_bidder)
    for field in ('total_price', 'discount', 'total_after_discount', 'freight', 'vat', 'amount'):
        setattr(po, field, getattr(cpd, field))
    if not po.discount:
        po.discount = 0.00
    if not po.freight:
        po.freight = 0.00
    po.save()
    for it in ComparisonPriceItem.objects.filter(cp = cp.id, bidder = cpd).order_by('id'):
        PurchaseOrderItem.objects.create(
            po = po,
            item = it.item,
            quantity = it.quantity,
            unit = it.unit,
            unit_price = it.unit_price,
            discount = it.discount,
            price = it.price,
            description = it.description,
        )

def can_create_po_from_cp(user, cp):
    """สร้างใบสั่งซื้อจากใบเปรียบเทียบราคาได้ (เหมือนเงื่อนไขปุ่มสร้างในหน้ารายการ):
    ผู้จัดทำที่อยู่บริษัทของใบ หรือ superuser และใบต้องส่งแล้ว ไม่ยกเลิก ตรวจสอบ/อนุมัติแล้ว
    (ยอดเกิน 200,000 ต้องผ่านผู้อนุมัติพิเศษด้วย)"""
    if not (user.is_superuser or (is_cp_owner(user, cp) and user_in_branch_company(user, cp.branch_company))):
        return False
    if cp.is_draft or cp.is_cancel:
        return False
    if cp.examiner_status_id != 2 or cp.approver_status_id != 2:
        return False
    if cp.is_special_approve_cm and cp.special_approver_status_id != 2:
        return False
    return True

@login_required(login_url='signIn')
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def createPOFromComparisonPrice(request, cp_id):
    """สร้างใบสั่งซื้อจากใบเปรียบเทียบราคา: ดึงผู้จำหน่าย ราคา และรายการสินค้าจากร้านที่เลือกมาให้ครบ
    แล้วไปกรอกข้อมูลที่เหลือ ประเมินร้านค้า และบันทึกแบบร่าง/ส่งอนุมัติ ในหน้าเดียว (editPOItem)"""
    cp = get_object_or_404(ComparisonPrice, id = cp_id)

    #สร้างใบสั่งซื้อจากใบเปรียบเทียบนี้ไปแล้ว ไปหน้าแก้ไขใบเดิม (กันสร้างซ้ำตอนกดซ้ำ/ย้อนกลับ)
    po = PurchaseOrder.objects.filter(cp = cp, is_cancel = False).order_by('-id').first()
    if po:
        return redirect('editPOItem', po_id = po.id, isFromPR = 'False', isReApprove = 'False')

    #สร้างใบสั่งซื้อด้วยปุ่ม (POST) เท่านั้น
    if request.method != 'POST':
        return redirect('viewComparePricePO')

    if not can_create_po_from_cp(request.user, cp):
        return HttpResponseForbidden('ไม่มีสิทธิสร้างใบสั่งซื้อ/ใบสั่งจ้างจากใบเปรียบเทียบราคานี้ หรือใบเปรียบเทียบราคายังไม่ได้รับการอนุมัติ')

    try:
        cpd = ComparisonPriceDistributor.objects.get(cp = cp, distributor = cp.select_bidder)
    except (ComparisonPriceDistributor.DoesNotExist, ComparisonPriceDistributor.MultipleObjectsReturned):
        messages.error(request, 'ไม่สามารถสร้างใบสั่งซื้อ/ใบสั่งจ้างได้ เนื่องจากใบเปรียบเทียบราคา ' + str(cp.ref_no) + ' ยังไม่ได้เลือกผู้จำหน่าย')
        return redirect('viewComparePricePO')

    with transaction.atomic():
        #ล็อกแถวใบเปรียบเทียบ แล้วเช็คซ้ำ กันคำขอที่ส่งมาพร้อมกัน (ดับเบิลคลิก) สร้างใบสั่งซื้อ 2 ใบ
        cp = ComparisonPrice.objects.select_for_update().get(id = cp.id)
        po = PurchaseOrder.objects.filter(cp = cp, is_cancel = False).order_by('-id').first()
        if po:
            return redirect('editPOItem', po_id = po.id, isFromPR = 'False', isReApprove = 'False')

        po = PurchaseOrder(
            cp = cp,
            distributor = cp.select_bidder,
            credit = cpd.credit,
            vat_type = cpd.vat_type,
            quotation_pdf = cpd.quotation_pdf,
            stockman_user = cp.organizer,
            #ผู้อนุมัติดึงมาจากใบเปรียบเทียบราคาเสมอ (ถ้าเป็นยอดเกิน 200,000 ใช้ผู้อนุมัติพิเศษ)
            approver_user = cp.special_approver_user if cp.is_special_approve_cm else cp.approver_user,
            approver_status_id = 1,
            #แบบร่าง: อนุมัติอัตโนมัติตอนกดบันทึกและส่งอนุมัติใน editPOItem (ถ้าใบเปรียบเทียบอนุมัติแล้ว)
            is_draft = True,
            address_company = cp.address_company,
            branch_company = cp.branch_company,
            created = cp.select_bidder_update if cp.select_bidder_update else cp.created,
        )
        po.save()
        copy_cp_price_and_items_to_po(po, cp)

        cp.po_ref_no = po.ref_no
        cp.save()

    return redirect('editPOItem', po_id = po.id, isFromPR = 'False', isReApprove = 'False')

@login_required(login_url='signIn')
def createPOItemFromComparisonPrice(request, po_id):
    """หน้าเดิม (ขั้นที่ 2) รวมเข้ากับ editPOItem แล้ว: ใบที่สร้างไว้แต่ยังไม่มีรายการสินค้า
    ให้ดึงรายการและราคาจากใบเปรียบเทียบราคามาใส่ แล้วไปหน้า editPOItem"""
    po = get_object_or_404(PurchaseOrder, id = po_id)
    forbidden = po_edit_forbidden(request.user, po)
    if forbidden:
        return forbidden
    if po.cp_id and not PurchaseOrderItem.objects.filter(po = po).exists():
        #ลิงก์เดิมเปิดด้วย GET: ล็อกแถวใบสั่งซื้อแล้วเช็คซ้ำ กันเปิดพร้อมกันแล้วคัดลอกรายการ 2 ชุด
        try:
            with transaction.atomic():
                po = PurchaseOrder.objects.select_for_update().get(id = po.id)
                if not PurchaseOrderItem.objects.filter(po = po).exists():
                    copy_cp_price_and_items_to_po(po, po.cp)
        except (ComparisonPriceDistributor.DoesNotExist, ComparisonPriceDistributor.MultipleObjectsReturned):
            #ใบเปรียบเทียบยังไม่ได้เลือกผู้จำหน่าย (หรือเลือกไม่ชัดเจน) ดึงรายการมาไม่ได้
            messages.error(request, 'ไม่สามารถดึงรายการสินค้าจากใบเปรียบเทียบราคา ' + str(po.cp.ref_no) + ' ได้ เนื่องจากยังไม่ได้เลือกผู้จำหน่าย')
            return redirect('viewPO')
    return redirect('editPOItem', po_id = po.id, isFromPR = 'False', isReApprove = 'False')

@login_required(login_url='signIn')
def viewCPApprove(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    #ไม่แสดงใบที่ยกเลิกแล้ว (ใบเก่าที่ยกเลิกแล้วขอเปลี่ยนแปลงค้างไว้ อาจมีสถานะรอดำเนินการ)
    data = ComparisonPrice.objects.filter(Q(examiner_status_id = 1) | Q(approver_status_id = 1) & ~Q(examiner_status_id = 3), select_bidder_id__isnull = False, is_draft = False, is_cancel = False, branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = ComparisonPriceFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs
    data = data.prefetch_related('comparisonpricedistributor_set__distributor')  # รายชื่อร้านที่เสนอราคาในตาราง

    bidder = ComparisonPriceDistributor.objects.filter(cp__in=data)
    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    attach_cp_item_list(dataPage)  # รายการสินค้าของแต่ละใบ (query เดียวทั้งหน้า)
    context = {
        'cps':dataPage,
        'filter':myFilter,
        'bidder':bidder,
        'ap_cp_page': "tab-active",
        'ap_cp_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "comparePricePOApprove/viewCPApprove.html",context)

#ใบเปรียบเทียบถัดไปที่รอตรวจสอบ/อนุมัติ/อนุมัติพิเศษของ user (เงื่อนไขเดียวกับหน้า home)
def next_cp_approve(request, company_in, permiss_cm, exclude_id):
    q = Q(examiner_status = 1, examiner_user = request.user) | Q(examiner_status = 2, approver_status = 1, approver_user = request.user)
    if permiss_cm:
        pm = BasePermission.objects.filter(codename = 'CASCP').first()
        if pm:
            special_cp = ComparisonPriceDistributor.objects.filter(cp__examiner_status = 2, cp__approver_status = 2, cp__special_approver_status = 1, cp__is_draft = False, cp__is_cancel = False, is_select = True, amount__range=(pm.ap_amount_min, pm.ap_amount_max), cp__cm_type_id__isnull = True, cp__branch_company__code__in = permiss_cm).values("cp")
            q |= Q(pk__in = special_cp)
    return ComparisonPrice.objects.filter(q, is_draft = False, is_cancel = False, branch_company__code__in = company_in).exclude(id = exclude_id).first()

def printCPApprove(request, cp_id, isFromHome):
    active = request.session.get('company_code', 'ALL')

    try:
        company_in = findCompanyIn(request)
    except:
        company_in = BaseBranchCompany.objects.filter(code = active).values('code')

    try:
        bidder_oldest = ComparisonPriceDistributor.objects.filter(cp = cp_id).order_by('id').first()
        items_oldest = ComparisonPriceItem.objects.filter(bidder = bidder_oldest.id)
    except (ComparisonPriceDistributor.DoesNotExist, ComparisonPriceItem.DoesNotExist, AttributeError):
        items_oldest = None

    cp = ComparisonPrice.objects.get(id=cp_id)
    bc = BaseBranchCompany.objects.get(code = cp.branch_company)

    baseSparesType = BaseSparesType.objects.all()

    #ordering เรียงตามราคา แต่ต้อง tie-break ด้วย bidder id (ลำดับที่คีย์ร้านค้า) ให้ทั้ง 2 queryset
    #ให้ลำดับร้านค้าตรงกันเสมอ ไม่งั้นตอนที่ amount/total_after_discount เท่ากัน คอลัมน์ร้านค้ากับ
    #ช่องราคาสินค้าในตารางจะสลับกัน
    bidder = ComparisonPriceDistributor.objects.filter(cp = cp_id).order_by('amount', 'total_after_discount', 'id')
    itemName = ComparisonPriceItem.objects.filter(cp = cp_id).order_by('bidder__amount', 'bidder__total_after_discount', 'bidder__id', 'id')

    isApprover = False
    isExaminer = False
    isApproverSpecial = False

    #หาว่าเป็นใบเปรียบเทียบ(ยอดเกิน 200,000) แบบอนุมัติ 3 คนหรือไม่เพื่อทำ form อนุมัติแบบอนุมัติ 3
    isSpecialCP = is_special_approver_cp(cp_id)

    try:
        cpd_select = ComparisonPriceDistributor.objects.get(cp = cp, distributor = cp.select_bidder)
    except ComparisonPriceDistributor.DoesNotExist:
        cpd_select = None


    #ยังไม่ได้เลือกร้านค้า (cpd_select เป็น None) ตรวจสอบ/อนุมัติไม่ได้
    if cpd_select:
        try:
            ex_item = ComparisonPrice.objects.get(id = cp_id, select_bidder = cpd_select.distributor, examiner_status = 1, examiner_user = request.user, is_draft = False, is_cancel = False)
            if(ex_item):
                isExaminer = True
        except ComparisonPrice.DoesNotExist:
            ex_item = None

        try:
            ap_item = ComparisonPrice.objects.get(id = cp_id, select_bidder = cpd_select.distributor, approver_status = 1, approver_user = request.user, is_draft = False, is_cancel = False)
            if(ap_item):
                isApprover = True
        except ComparisonPrice.DoesNotExist:
            ap_item = None

    #หาว่าเป็นคนที่มีสิทธิอนุมัติคนที่ 2 ในใบเปรียบเทียบนี้หรือไม่
    #get permission with position login
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)

        permiss = BasePermission.objects.filter(codename ='CASCP')
        permiss_cm = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename='CASCP', branch_company__code__in = company_in).values('branch_company__code')
    except:
        permiss_cm  = None

    try:
        in_company = BaseBranchCompany.objects.filter(userprofile = user_profile, code__in = permiss_cm).exists()
    except:
        pass

    #ใบสั่งซื้อที่ fix ตามสิทธิ

    #เคสที่ดึงมาจากใบเปรียบเทียบมีชื่อคนอนุมัติอยู่แล้ว
    if permiss_cm and in_company:
        try:
            #ดึงข้อมูล PurchaseOrder
            isApproverSpecial = ComparisonPrice.objects.filter(id = cp_id, examiner_status = 2, approver_status = 2, special_approver_status = 1, is_special_approve_cm = True, is_draft = False, is_cancel = False, branch_company__code__in = permiss_cm).exists() #หาสถานะรอดำเนินการของผู้อนุมัติ
        except ComparisonPrice.DoesNotExist:
            pass


    ''' ผู้ตรวจสอบและผู้อนุมัติใบเปรียบเทียบราคาแบบเก่าเปลี่ยนเป็นแบบ fix ชื่อ
    #get permission with position login
    #ผู้ตรวจสอบ
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)
        permiss = BasePermission.objects.filter(codename__in= ['CAECP1','CAECP2','CAECP3','CAECP4','CAECPD','CAECPA'])
        isPermissAE = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename__in= ['CAECP1','CAECP2','CAECP3','CAECP4','CAECPD','CAECPA']).prefetch_related(Prefetch('base_permission', queryset=permiss)).values('base_permission')
    except:
        isPermissAE = None

    pmAE = []
    if(isPermissAE):
        for i in isPermissAE:
            obj = BasePermission.objects.get(id = i['base_permission'])
            pmAE.append(obj)

    #ผู้อนุมัติ
    try:
        permiss = BasePermission.objects.filter(codename__in= ['CAACP1','CAACP2','CAACP3','CAACP4','CAACPD','CAACPA'])
        isPermissAA = PositionBasePermission.objects.filter(position_id = user_profile.position_id, base_permission__codename__in= ['CAACP1','CAACP2','CAACP3','CAACP4','CAACPD','CAACPA']).prefetch_related(Prefetch('base_permission', queryset=permiss)).values('base_permission')
    except:
        isPermissAA = None

    pmAA = []
    if(isPermissAA):
        for i in isPermissAA:
            obj = BasePermission.objects.get(id = i['base_permission'])
            pmAA.append(obj)


    if isPermissAA and cpd_select:
        for aa in pmAA:
            if aa.codename == 'CAACPD' or aa.codename == 'CAACPA':
                try:
                    if aa.codename == 'CAACPD' and cp.cm_type.id == '1':
                        isApprover = True
                    if aa.codename == 'CAACPA' and cp.cm_type.id == '2':
                        isApprover = True
                except:
                    pass
            else:
                if aa.ap_amount_min <= cpd_select.amount <= aa.ap_amount_max and cpd_select.cp.cm_type is None:
                    isApprover = True


    if isPermissAE and cpd_select:
        for ae in pmAE:
            if ae.codename == 'CAECPD' or ae.codename == 'CAECPA':
                try:
                    if ae.codename == 'CAECPD' and cp.cm_type.id == '1':
                        isExaminer = True
                    if ae.codename == 'CAECPA' and cp.cm_type.id == '2':
                        isExaminer = True
                except:
                    pass
            else:
                if ae.ap_amount_min <= cpd_select.amount <= ae.ap_amount_max and cpd_select.cp.cm_type is None:
                    isExaminer = True

    '''

    pr_ref_no = ""
    new_pr_id = dict()
    if items_oldest:
        for obj in items_oldest:
            if obj.item.requisit.purchase_requisition_id not in new_pr_id:
                new_pr_id[obj.item.requisit.purchase_requisition_id] = obj

    new_pr = dict()
    for id in new_pr_id:
        try:
            pr = PurchaseRequisition.objects.get(id = id)
            pr_ref_no += pr.ref_no + ", "
            new_pr[pr] = pr
        except PurchaseRequisition.DoesNotExist:
            pass

    if request.method == 'POST':
        post_status = request.POST['status'] or None
        status = BaseApproveStatus.objects.get(name = post_status)

        reject_reason = get_reject_reason(request, status)
        if reject_reason is False:
            return redirect('printCPApprove', cp_id = cp_id, isFromHome = isFromHome)

        #ล็อกแถวใบเปรียบเทียบก่อนแก้สถานะ (ลำดับล็อก CP -> PO: settle_waiting_pos ล็อกใบสั่งซื้อทีหลัง กัน deadlock)
        #และแก้บนแถวล่าสุด ไม่เขียนทับการเปลี่ยนแปลงที่เพิ่ง commit
        with transaction.atomic():
            obj = ComparisonPrice.objects.select_for_update().get(id = cp_id)
            if reject_reason and (isApprover or isExaminer or isApproverSpecial):
                obj.reject_reason = reject_reason
            #ผู้อนุมัติ
            if(isApprover and isExaminer):
                obj.examiner_status = status
                obj.examiner_user_id = request.user.id
                obj.examiner_update = datetime.datetime.now()

                obj.approver_status = status
                obj.approver_user_id = request.user.id
                obj.approver_update = datetime.datetime.now()
            elif(isApprover):
                obj.approver_status = status
                obj.approver_user_id = request.user.id
                obj.approver_update = datetime.datetime.now()
            elif(isExaminer):
                obj.examiner_status = status
                obj.examiner_user_id = request.user.id
                obj.examiner_update = datetime.datetime.now()
            elif(isApproverSpecial):
                obj.special_approver_status = status
                obj.special_approver_user_id = request.user.id
                obj.special_approver_update = datetime.datetime.now()
            obj.save()
            settle_waiting_pos(obj)
        return redirect('printCPApprove', cp_id = cp_id, isFromHome = isFromHome)

    #อนุมัติแล้ว (ไม่เหลือขั้นที่ต้องอนุมัติ) แสดงปุ่มรายการถัดไปแทนปุ่มปริ้น
    next_cp = None
    if request.user.is_authenticated and not (isExaminer or isApprover or isApproverSpecial):
        uid = request.user.id
        if (cp.examiner_user_id == uid and cp.examiner_status_id != 1) or (cp.approver_user_id == uid and cp.approver_status_id != 1) or (cp.special_approver_user_id == uid and cp.special_approver_status_id != 1):
            next_cp = next_cp_approve(request, company_in, permiss_cm, cp.id)

    context = {
        'cp':cp,
        'bidder' : bidder,
        'items_oldest' : items_oldest,
        'itemName':itemName,
        'baseSparesType':baseSparesType,
        'new_pr': new_pr,
        'pr_ref_no': pr_ref_no,
        'isApprover': isApprover,
        'isExaminer': isExaminer,
        'isFromHome': isFromHome,
        'isApproverSpecial': isApproverSpecial,
        'isSpecialCP':isSpecialCP,
        'next_cp':next_cp,
        'bc':bc,
        'ap_cp_page': "tab-active",
        'ap_cp_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, 'comparePricePOApprove/printCPApprove.html',context)

def searchItemExpress(request):
    strName = "<ul class='list-group list-group-flush'>"
    name = request.GET.get('title', None)
    product = Product.objects.filter(name__icontains=name)
    index = 1
    for i in product:
        strName += "<li class='list-group-item'>"+ str(index) + ")  " + i.id + "  " + i.name + "</li>"
        index += 1
    strName += "</ul>"

    data = {
        'instance': strName,
    }
    return JsonResponse(data)

def viewReceive(request):
    active = request.session.get('company_code', 'ALL')
    data = PurchaseOrder.objects.filter(approver_status_id = 2, is_receive = False, is_cancel = False, branch_company__code = active)

    #กรองข้อมูล
    myFilter = PurchaseOrderFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    prs = PurchaseOrderItem.objects.filter(po__in=data).values('item__requisit__pr_ref_no','item__requisit__purchase_requisition_id','po')
    context = {
        'pos':dataPage,
        'filter':myFilter,
        'prs':prs,
        'rc_page': "tab-active",
        'rc_show': "show",
        active :"active show",
        "colorNav":"enableNav",
    }
    return render(request, 'receive/viewReceive.html',context)

def removeReceive(request, rc_id):
    rc = Receive.objects.get(id = rc_id)
    #ลบ item ใน PurchaseOrder ด้วย
    items = ReceiveItem.objects.filter(rc = rc)
    items.delete()
    #ลบ PurchaseOrder ทีหลัง
    rc.delete()
    return redirect('viewReceive')

def createReceive(request):
    #set ค่าเริ่มต้นของผู้รับสินค้า
    form = ReceiveForm(request.POST or None, initial={'receive_user': request.user})
    if form.is_valid():
        new_contact = form.save(commit=False)
        po = PurchaseOrder.objects.get(id = new_contact.po_id)
        new_contact.total_price = po.total_price
        new_contact.discount = po.discount
        new_contact.total_after_discount = po.total_after_discount
        new_contact.vat = po.vat
        new_contact.amount = po.amount
        new_contact.freight = po.freight
        new_contact.save()

        #create receive item
        items = PurchaseOrderItem.objects.filter(po = new_contact.po)
        if items:
            for item in items:
                rc_item = ReceiveItem.objects.create(
                    item = item.item,
                    quantity = item.quantity,
                    unit = item.unit,
                    unit_price = item.unit_price,
                    price = item.price,
                    rc = new_contact,
                )
                rc_item.save()

        return HttpResponseRedirect(reverse('editReceiveItem', args=(new_contact.pk,)))
    context = {
        'form' : form,
        'rc_page': "tab-active",
        'rc_show': "show",
    }
    return render(request, 'receive/createReceive.html',context)

def editReceiveItem(request, rc_id):
    rc = Receive.objects.get(id = rc_id)
    items = PurchaseOrderItem.objects.filter(po = rc.po)

    if request.method == "POST":
        formset = ReceiveItemInlineFormset(request.POST, request.FILES, instance=rc)
        receive_form = ReceivePriceForm(request.POST, instance=rc)
        if formset.is_valid() and receive_form.is_valid():
            # save ราคาใบ po
            receive_form.save()
            # save po item
            instances = formset.save(commit=False)
            for instance in instances:
                instance.save()
            formset.save_m2m()
            return redirect('viewReceive')
    else:
        formset = ReceiveItemInlineFormset(instance=rc)
        receive_form = ReceivePriceForm(instance=rc)

    context = {
        'rc': rc,
        'items': items,
        'receive_form': receive_form,
        'formset': formset,
        'rc_page': "tab-active",
        'rc_show': "show",
    }
    return render(request, 'receiveItem/editReceiveItem.html',context)

#ดึงรายการใบขอซื้อกลับมาทำใหม่
def reBuyPR(request, pr_id):
    active = request.session.get('company_code', 'ALL')
    pr = PurchaseRequisition.objects.get(id = pr_id)

    try:
        pr_item = RequisitionItem.objects.filter(requisit = pr.requisition)
        for item in pr_item:
            #คำนวนจำนวนคงเหลือแบบเดียวกับ createCMorPO
            sum_po_cp = calculateSumQuantityCPAndPOItem(item)
            q_remain = item.quantity_pr - sum_po_cp
            #เปิดให้ซื้อใหม่เฉพาะรายการที่ยังมีจำนวนคงเหลือ
            if q_remain > 0:
                item.is_used = False
                item.save()

        pr.is_complete = False
        pr.note = pr.note[2:]
        pr.save()

        return HttpResponseRedirect(reverse('createCMorPO', args=(pr_id,)))
    except RequisitionItem.DoesNotExist:
        pass
    
    context = {
        'pr_page': "tab-active",
        'pr_show': "show",
        active :"active show",
        "disableTab":"disableTab",
        "colorNav":"disableNav"
    }

    return render(request, "purchaseRequisition/showPR.html", context)

def can_request_pr_re_approve(user, pr):
    """ขอเปลี่ยนแปลงรายละเอียดใบขอซื้อได้เฉพาะกลุ่มพัสดุ ที่อยู่บริษัทของใบขอซื้อ
    (เงื่อนไขเดียวกับปุ่ม "ขอเปลี่ยนแปลงรายละเอียดรายการ" ในหน้า showPR)"""
    return is_supplies(user) and user_in_branch_company(user, pr.branch_company)

def is_pr_item_in_cp_or_po(pr):
    """มีสินค้าในใบขอซื้อนี้ถูกดึงไปออกใบเปรียบเทียบราคา หรือใบสั่งซื้อแล้ว (ไม่นับใบที่ยกเลิก)
    ใช้ห้ามขอเปลี่ยนแปลงรายละเอียดใบขอซื้อ เพราะรายการจะไม่ตรงกับเอกสารที่ออกไปแล้ว"""
    in_po = PurchaseOrderItem.objects.filter(item__requisit = pr.requisition_id, po__is_cancel = False).exists()
    if in_po:
        return True
    #ComparisonPriceItem.cp เป็น id ของใบเปรียบเทียบ (IntegerField ไม่ใช่ ForeignKey)
    cancelled_cp = ComparisonPrice.objects.filter(is_cancel = True).values('id')
    return ComparisonPriceItem.objects.filter(item__requisit = pr.requisition_id).exclude(cp__in = cancelled_cp).exists()

@login_required(login_url='signIn')
@require_POST
def requestPRReApprove(request, pr_id):
    """ขอเปลี่ยนแปลงรายละเอียดรายการใบขอซื้อ: ใบที่อนุมัติแล้วกลับเป็นรอดำเนินการ และเป็นแบบร่างก่อน
    ผู้อนุมัติจะเห็น/อนุมัติได้หลังกด "บันทึกและส่งอนุมัติ" ในหน้า reApprovePR
    รับเฉพาะ POST (มี CSRF) แทนการเปลี่ยนสถานะตอนเปิดหน้า reApprovePR"""
    pr = get_object_or_404(PurchaseRequisition, id = pr_id)
    if not can_request_pr_re_approve(request.user, pr):
        return HttpResponseForbidden('ไม่มีสิทธิขอเปลี่ยนแปลงรายละเอียดใบขอซื้อนี้')
    #ใบที่อนุมัติ/ไม่อนุมัติแล้ว รวมถึงใบที่ผู้ขอซื้อไม่อนุมัติ (purchase_status 3) ต้องตั้งสถานะใหม่
    #ใบที่ขอเปลี่ยนแปลงไปแล้ว (รอดำเนินการ) ไม่ต้องตั้งค่าใหม่ เช่น ใบที่ส่งอนุมัติใหม่แล้วจะไม่ถูกดึงกลับเป็นแบบร่าง
    needs_reset = pr.approver_status_id != 1 or pr.purchase_status_id == 3

    #ใบที่ยังไม่ได้ขอเปลี่ยนแปลง แต่สินค้าถูกดึงไปออกใบเปรียบเทียบราคา/ใบสั่งซื้อแล้ว ห้ามขอเปลี่ยนแปลง
    if needs_reset and is_pr_item_in_cp_or_po(pr):
        messages.error(request, "ไม่สามารถขอเปลี่ยนแปลงรายละเอียดได้ เนื่องจากสินค้าในใบขอซื้อนี้ถูกนำไปออกใบเปรียบเทียบราคาหรือใบสั่งซื้อ/ใบสั่งจ้างแล้ว")
        return redirect('showPR', pr_id = pr.id, mode = 1)

    if needs_reset:
        pr.approver_status_id = 1 #กำหนดค่าเริ่มต้น
        pr.approver_update = None
        pr.reject_reason = None
        #ผู้ขอซื้อไม่อนุมัติ: กลับเป็นอนุมัติแล้ว เหมือนตอนสร้างใบขอซื้อ (createPR ตั้ง purchase_status เป็น 2 ให้เลย)
        if pr.purchase_status_id == 3:
            pr.purchase_status_id = 2
            pr.purchase_update = datetime.datetime.now()

        #ถ้า 2 ตัวแรก เกิดจากการ CLOSE ให้ตัดออก
        if pr.note and pr.note[:2] == 'C#':
            pr.note = pr.note[2:]

        pr.is_complete = False
        pr.is_re_approve = True #เพิ่มสถานะ re_approve
        pr.is_draft = True #เป็นแบบร่างก่อน ยังไม่ส่งไปหาผู้อนุมัติ
        pr.save()

        RequisitionItem.objects.filter(requisit = pr.requisition).update(is_used = False)
    return redirect('reApprovePR', pr_id = pr.id)

@login_required(login_url='signIn')
def reApprovePR(request, pr_id):
        active = request.session.get('company_code', 'ALL')
        bc = BaseBranchCompany.objects.get(code = active)

        pr = get_object_or_404(PurchaseRequisition, id = pr_id)
        if not can_request_pr_re_approve(request.user, pr):
            return HttpResponseForbidden('ไม่มีสิทธิแก้ไขใบขอซื้อนี้')
        #แก้ไขได้เฉพาะใบที่กด "ขอเปลี่ยนแปลงรายละเอียดรายการ" แล้ว (requestPRReApprove) และยังรออนุมัติ
        if not (pr.is_re_approve and pr.approver_status_id == 1):
            messages.warning(request, "กรุณากด ขอเปลี่ยนแปลงรายละเอียดรายการ ที่หน้าใบขอซื้อก่อน")
            return redirect('showPR', pr_id = pr.id, mode = 1)

        items = RequisitionItem.objects.filter(requisit = pr.requisition)

        requisition = Requisition.objects.get(id = pr.requisition.id)
            
        baseUrgency = BaseUrgency.objects.all()
        baseUnit = BaseUnit.objects.all()
        baseProduct = Product.objects.all().values('id', 'name')
        #ถ้ามีประเภทใบขอเบิก ดึงตามประเภทใบขอเบิก
        if requisition.rq_type:
            baseCar = BaseCar.objects.filter(Q(rq_type = requisition.rq_type)| Q(rq_type = 4)).values('id', 'code', 'name')
            baseRepairType = BaseRepairType.objects.filter(Q(rq_type = requisition.rq_type)| Q(rq_type = 4)).values('id', 'name')
        else:
            baseCar = BaseCar.objects.all().values('id', 'code', 'name')
            baseRepairType = BaseRepairType.objects.all().values('id', 'name')

        #form
        form_pr = PurchaseRequisitionForm(request, instance=pr)
        if request.method == 'POST':
            form_pr = PurchaseRequisitionForm(request, request.POST, instance=pr)
            if form_pr.is_valid():
                new_contact = form_pr.save(commit = False)
                #บันทึกแบบร่าง = ยังไม่ส่งไปหาผู้อนุมัติ / บันทึกและส่งอนุมัติ = ส่งให้ผู้อนุมัติอนุมัติใหม่
                new_contact.is_draft = is_save_draft(request)
                new_contact.save()
                if new_contact.is_draft:
                    messages.info(request, "บันทึกแบบร่างใบขอซื้อ " + str(new_contact.ref_no) + " เรียบร้อยแล้ว")
                else:
                    messages.info(request, "ส่งอนุมัติใบขอซื้อ " + str(new_contact.ref_no) + " ใหม่เรียบร้อยแล้ว")
                #กลับไปหน้า purchaseRequisition/ แท็ปแบบร่าง หรือ กำลังดำเนินการ แล้วเลื่อนไปที่แถวของใบนี้
                return redirect_list_focus('viewPR', new_contact)

        #ถ้า user มีสิทธิ edit pr
        #แก้ไขรายการสินค้า: หน้านี้เข้าได้เฉพาะกลุ่มพัสดุอยู่แล้ว (can_request_pr_re_approve)
        canEditItems = is_supplies(request.user)

        context = {
            'users' : items,
            'requisition' : requisition,
            'pr' : pr,
            'baseUrgency' : baseUrgency,
            'baseUnit' : baseUnit,
            'baseProduct' : baseProduct,
            'baseCar': baseCar,
            'baseRepairType': baseRepairType,
            'bc':bc,
            'form_pr':form_pr,
            'canEditItems' : canEditItems,
            'pr_page': "tab-active",
            'pr_show': "show",
            active :"active show",
            "disableTab":"disableTab",
            "colorNav":"disableNav"
        }

        return render(request, "purchaseRequisition/reApprovePR.html", context)

def closePR(request, pr_id):
    pr = PurchaseRequisition.objects.get(id = pr_id)
    requisition = Requisition.objects.get(purchase_requisition_id = pr_id)
    r_items = RequisitionItem.objects.filter(requisit = requisition.id)
    #set pr ทำรายการสำเร็จ
    pr.is_complete = True
    #ใส่ stamp ว่าเกิดจากการ CLOSE
    if pr.note:
        pr.note = "C#" + pr.note
    else:
        pr.note = "C#"

    pr.save()
    #set รายการสินค้า นำไปใช้แล้ว
    for i in r_items:
        i.is_used = True
        i.save()
    return redirect('viewPR')

def export(request):
    person_resource = DistributorResource()
    dataset = person_resource.export()
    response = HttpResponse(dataset.xls, content_type='application/vnd.ms-excel')
    response['Content-Disposition'] = 'attachment; filename="persons.xls"'
    return response

def correct_date_format(date_str):
    formats = ['%Y-%m-%d %H:%M:%S', '%d/%m/%Y']
    for date_format in formats:
        try:
            date_obj = datetime.datetime.strptime(date_str, date_format)
            return date_obj.strftime('%Y-%m-%d')
        except ValueError:
            continue
    return "Invalid date format"

def uploadReceive(request):
    active = request.session.get('company_code', 'ALL')
    if request.method == 'POST':
        uploaded_file = request.FILES.get('myfile', False)
        df = pd.read_excel(uploaded_file)
        df = df.dropna(how='all')
        filtered_data = df.values.tolist()

        if filtered_data:
            preview_data = []

            for data in filtered_data:

                if not data or len(data) <= 10 or data[1] is None or data[10] is None or pd.isna(data[1]) or pd.isna(data[10]):
                    continue
                else:
                    strRefNo = data[10]
                    refNo = strRefNo.split(' ')[0] if ' ' in strRefNo else strRefNo

                    #change data[1] to corract format
                    data_col_1 = correct_date_format(str(data[1]))

                    preview_data.append({
                        "po_ref_no": refNo,
                        "po_receive_update": data_col_1,
                    })

        # Store preview data in session temporarily
        request.session['preview_data'] = preview_data

        # Return preview data to the template for rendering
        context = {
            'preview_data': preview_data,
            'rc_page': "tab-active",
            'rc_show': "show",
            active: "active show",
            "disableTab": "disableTab",
            "colorNav": "disableNav",
        }
        return render(request, 'receive/uploadReceive.html', context)

    # If no POST data, render the upload form
    context = {
        'rc_page': "tab-active",
        'rc_show': "show",
        active: "active show",
        "disableTab": "disableTab",
        "colorNav": "disableNav",
    }
    return render(request, 'receive/uploadReceive.html', context)

def confirmUpload(request):
    if request.method == 'POST':
        preview_data = request.session.get('preview_data', [])

        for data in preview_data:
            try:
                po = PurchaseOrder.objects.get(ref_no=data['po_ref_no'])
                po.is_receive = True
                po.receive_update = data['po_receive_update']
                po.save()
                
                try:
                    rd = RateDistributor.objects.filter(po=po).order_by('-id').first()
                    #คำนวน rating (duration_rate) ระยะเวลาที่รับจริง - วันที่กำหนดรับของ
                    #ถ้าปีห่างกันมากกว่าแสดงว่าปีเป็น คศ และ พศ ให้ทำการแปลงเป็นคศ ก่อน

                    if rd:
                        if years_between(po.due_receive_update, data['po_receive_update']) > 500:
                            durationRate = calculateDurationRate(convertDateBEtoBC(str(data['po_receive_update'])), po.due_receive_update)
                        else:
                            durationRate = calculateDurationRate(data['po_receive_update'], po.due_receive_update)
                                
                        #ต้องมีคะแนนประเมินทุกรายการถึงจะให้คำนวน totalRate ได้
                        if rd.price_rate and rd.quantity_rate and durationRate and rd.service_rate and rd.safety_rate:
                            #คำนวน rating (total_rate)
                            totalRate = calculateTotalRate(rd.price_rate, rd.quantity_rate, durationRate, rd.service_rate, rd.safety_rate)
                            #คำนวน grade rate
                            grade_rate = calculateGradeRate(totalRate)

                            rd.duration_rate = durationRate
                            rd.total_rate = totalRate
                            rd.grade_id = grade_rate
                            rd.save()
                except RateDistributor.DoesNotExist:
                    pass

                try:
                    po_item = PurchaseOrderItem.objects.filter(po__ref_no = data['po_ref_no'])
                    for i in po_item: 
                        i.is_receive = True
                        i.save()
                        try:
                            item = RequisitionItem.objects.get(id = i.item_id)
                            item.is_receive = True
                            item.save()
                        except RequisitionItem.DoesNotExist:
                            pass
                except PurchaseOrderItem.DoesNotExist or PurchaseOrderItem.MultipleObjectsReturned:
                    pass

            except PurchaseOrder.DoesNotExist:
                pass

        # Clear preview data from session after saving
        request.session.pop('preview_data', None)
        return redirect('viewReceive')

    return redirect('uploadReceive')

def showReceive(request, rc_id):
    rc = Receive.objects.get(id = rc_id)
    items = ReceiveItem.objects.filter(rc = rc)

    context = {
        'rc':rc,
        'items':items,
        'rc_page': "tab-active",
        'rc_show': "show",
    }
    return render(request, 'receive/showReceive.html',context)

def viewRequisitionHistory(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    month = datetime.datetime.now().month
    year = datetime.datetime.now().year
    #data = Requisition.objects.filter(created__year__lte = year,created__month__lt = month, purchase_requisition_id__isnull = False)
    
    data = Requisition.objects.filter(is_edit = False, branch_company__code__in = company_in)
    #data = Requisition.objects.filter(Q(invoice_id__isnull = False) | Q(purchase_requisition_id__isnull = False) , branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = RequisitionFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
            'requisitions':dataPage,
            'filter':myFilter,
            'h_requisitions_page': "tab-active",
            'h_requisitions_show': "show",
            active :"active show",
            "colorNav":"enableNav"
    }

    return render(request,'history/viewRequisition.html', context)

@login_required(login_url='signIn')
def viewPRHistory(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    
    data = PurchaseRequisition.objects.filter(Q(purchase_status_id = 2, approver_status_id = 2), branch_company__code__in = company_in)
    #requisit = PurchaseRequisition.objects.filter(Q(purchase_status_id = 2, approver_status_id = 2)).values("requisition")

    #กรองข้อมูล
    myFilter = PurchaseRequisitionFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    #สินค้าในใบพร้อมสถานะรับของจาก PO (po_received, po_receive_date) ไว้ทำป้ายสถานะ ดึงทีเดียวทั้งหน้า
    data = myFilter.qs.select_related('requisition').prefetch_related(
        Prefetch('requisition__requisitionitem_set',
                 queryset=annotate_item_receive(RequisitionItem.objects.all()), to_attr='status_items'))

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    '''
    ri = RequisitionItem.objects.filter(quantity_pr__gt=0, requisit__in = requisit)

    ri_dict = {}
    for item in ri:
        requisition_id = item.requisition_id
        if requisition_id not in ri_dict:
            ri_dict[requisition_id] = []
        ri_dict[requisition_id].append(item)   
    '''

    context = {
                'prs':dataPage,
                'filter':myFilter,
                'h_pr_page': "tab-active",
                'h_pr_show': "show",
                active :"active show",
                "colorNav":"enableNav"
              }

    return render(request,'history/viewPR.html',context)


@login_required(login_url='signIn')
def viewMAHistory(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    data = Maintenance.objects.filter(Q(is_cancel = True) | Q(is_complete__isnull=False), branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = MaintenanceFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
                'mas':dataPage,
                'filter':myFilter,
                'h_ma_page': "tab-active",
                'h_ma_show': "show",
                active :"active show",
                "colorNav":"enableNav"
              }

    return render(request,'history/viewMA.html',context)

def viewPOHistory(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    data = PurchaseOrder.objects.filter(Q(~Q(approver_status_id = 1), is_receive = True), is_cancel = False, branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = PurchaseOrderFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    attach_po_item_list(dataPage)
    prs = PurchaseOrderItem.objects.filter(po__in=data).values('item__requisit__pr_ref_no','item__requisit__purchase_requisition_id','item__product_name','po')
    context = {
        'pos':dataPage,
        'filter':myFilter,
        'prs': prs,
        'h_po_page': "tab-active",
        'h_po_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "history/viewPO.html", context)

def viewComparePricePOHistory(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    data = ComparisonPrice.objects.filter(Q(examiner_status_id = 2, approver_status_id = 2) & ~Q(special_approver_status_id = 3) & ~Q(special_approver_status_id = 1), is_cancel = False, branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = ComparisonPriceFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs
    data = data.prefetch_related('comparisonpricedistributor_set__distributor')  # รายชื่อร้านที่เสนอราคาในตาราง

    bidder = ComparisonPriceDistributor.objects.values('cp_id','distributor__name','distributor__id','amount').filter(cp__in=data)
    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    attach_cp_item_list(dataPage)  # รายการสินค้าของแต่ละใบ (query เดียวทั้งหน้า)

    prs = ComparisonPriceItem.objects.values('item__requisit__pr_ref_no','item__requisit__purchase_requisition_id','cp').annotate(Count('item')).order_by().filter(item__count__gt=0, cp__in=data)
    context = {
        'cps':dataPage,
        'filter':myFilter,
        'bidder':bidder,
        'prs': prs,
        'h_cp_page': "tab-active",
        'h_cp_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }

    return render(request, 'history/viewComparePricePO.html',context)

#Incomplate อันนี้ไม่ได้ใช้อยู่ 19-08-2024
def viewRequisitionHistoryIncomplete(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    month = datetime.datetime.now().month
    year = datetime.datetime.now().year
    #data = Requisition.objects.filter(created__year__lte = year,created__month__lt = month, purchase_requisition_id__isnull = False)
    data = Requisition.objects.filter(purchase_requisition_id__isnull = False, branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = RequisitionFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
            'requisitions':dataPage,
            'filter':myFilter,
            'h_i_requisitions_page': "tab-active",
            'h_i_requisitions_show': "show",
             active :"active show",
            "colorNav":"enableNav"
    }

    return render(request,'historyIncomplete/viewRequisition.html', context)

def viewPRHistoryIncomplete(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    data = PurchaseRequisition.objects.filter(Q(purchase_status_id = 3) | Q(approver_status_id = 3) | Q(approver_status_id = 4), branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = PurchaseRequisitionFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
                'prs':dataPage,
                'filter':myFilter,
                'h_i_pr_page': "tab-active",
                'h_i_pr_show': "show",
                active :"active show",
                "colorNav":"enableNav"
              }

    return render(request,'historyIncomplete/viewPR.html',context)

def viewPOHistoryIncomplete(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    data = PurchaseOrder.objects.filter(Q(approver_status_id = 3) | Q(is_cancel = True), branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = PurchaseOrderFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
        'pos':dataPage,
        'filter':myFilter,
        'h_i_po_page': "tab-active",
        'h_i_po_show': "show",
         active :"active show",
         "colorNav":"enableNav"
    }
    return render(request, "historyIncomplete/viewPO.html", context)

def viewComparePricePOHistoryIncomplete(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    data = ComparisonPrice.objects.filter(Q(examiner_status_id = 3) | Q(approver_status_id = 3) | Q(special_approver_status_id = 3) | Q(is_cancel = True), branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = ComparisonPriceFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs
    data = data.prefetch_related('comparisonpricedistributor_set__distributor')  # รายชื่อร้านที่เสนอราคาในตาราง

    bidder = ComparisonPriceDistributor.objects.values('cp_id','distributor__name','distributor__id','amount').filter(cp__in=data)
    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    attach_cp_item_list(dataPage)  # รายการสินค้าของแต่ละใบ (query เดียวทั้งหน้า)
    context = {
        'cps':dataPage,
        'filter':myFilter,
        'bidder':bidder,
        'h_i_cp_page': "tab-active",
        'h_i_cp_show': "show",
         active :"active show",
         "colorNav":"enableNav"
    }

    return render(request, 'historyIncomplete/viewComparePricePO.html',context)

def viewPOReport(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    data = PurchaseOrder.objects.filter(approver_status = 2, branch_company__code__in = company_in, is_cancel = False).distinct() #ใส่ distinct เพราะ filter purchaseorderitem__item__machine ทำให้เบิ้ลรายการตาม items

    #กรองข้อมูล
    myFilter = PurchaseOrderFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs
    data = data.select_related(
        'cp',
        'credit',
        'distributor',
        'pr',
        'stockman_user',
    )

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    dataPage.object_list = list(dataPage.object_list)
    attach_po_item_list(dataPage)  # รายการสินค้าของแต่ละใบ (query เดียวทั้งหน้า)

    po_ids = [po.id for po in dataPage.object_list if po.pr_id]
    pr_rows = (
        PurchaseOrderItem.objects
        .filter(
            po_id__in=po_ids,
            item__requisit__pr_ref_no__isnull=False,
        )
        .exclude(item__requisit__pr_ref_no='')
        .values(
            'po_id',
            'item__requisit__pr_ref_no',
            'item__requisit__purchase_requisition_id',
        )
        .distinct()
        .order_by('po_id', 'item__requisit__pr_ref_no')
    )

    prs_by_po = defaultdict(list)
    for pr in pr_rows:
        prs_by_po[pr['po_id']].append(pr)

    context = {
        'pos':dataPage,
        'filter':myFilter,
        'is_po_approve_report': is_po_approve_report(request.user),
        'prs_by_po':prs_by_po,
        'rp_po_page': "tab-active",
        'rp_po_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "report/viewPO.html", context)

def viewAllDetailsReport(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    base = (RequisitionItem.objects
            .filter(requisit__branch_company__code__in=company_in)
            .select_related('requisit', 'requisit__name', 'requisit__section', 'product',
                            'requisit__urgency', 'requisit__rq_type', 'requisit__car')
            .order_by('-requisit__ref_no', '-id'))

    myFilter = AllDetailsFilter(request.GET, queryset=base)
    qs = myFilter.qs.distinct()
    dashboard = _all_details_dashboard(qs)
    dashboard_cards = [
        {'label': 'ใบขอเบิก', 'value': dashboard['requisitions']},
        {'label': 'ใบขอซื้อ', 'value': dashboard['purchase_reqs']},
        {'label': 'ใบเปรียบเทียบ', 'value': dashboard['comparison_prices']},
        {'label': 'ใบสั่งซื้อ/ใบสั่งจ้าง', 'value': dashboard['purchase_orders']},
        {'label': 'รวมเป็นเงิน', 'value': dashboard['po_total_price']},
        {'label': 'ส่วนลด', 'value': dashboard['po_item_discount']},
        {'label': 'ส่วนลดท้ายบิล', 'value': dashboard['po_discount']},
        {'label': 'จำนวนเงินทั้งสิ้นรวม vat7%', 'value': dashboard['amount']},
    ]

    p = Paginator(qs, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    dataPage.object_list = list(dataPage.object_list)

    rows = _all_details_rows(dataPage.object_list, request.GET.get('search'))

    context = {
        'rows': rows,
        'page_obj': dataPage,
        'filter': myFilter,
        'dashboard': dashboard,
        'dashboard_cards': dashboard_cards,
        'rp_all_page': "tab-active",
        'rp_all_show': "show",
        active: "active show",
        "colorNav": "enableNav",
    }
    return render(request, "report/viewAllDetails.html", context)


def _decimal_or_none(raw):
    """Parse a free-text money/percent entry into a finite Decimal.

    Returns None for anything that is not a usable number. Both Decimal() and
    float() accept the IEEE literals ('NaN', 'nan', 'inf', 'Infinity',
    '-Infinity', ...), which a free-text CharField can perfectly well hold, so
    the finite check is what keeps them out -- without it a single such row
    poisons any running total for good, since nan + anything is nan.
    """
    if raw is None:
        return None
    text = str(raw).strip().replace(',', '')
    if not text:
        return None
    try:
        value = Decimal(text)
    except (InvalidOperation, ValueError):
        return None
    return value if value.is_finite() else None


def _item_discount_amount(raw, quantity, unit_price):
    """Monetary discount for one PO/CP item line.

    Mirrors calculateUnitDiscount(discount, quantity * unitPrice) -- the same
    function is defined in every PO and CP item template -- so a "%" entry is
    taken off that line's own base amount and anything else is already a plain
    amount. Unusable entries contribute nothing.
    """
    text = '' if raw is None else str(raw).strip()
    if '%' not in text:
        return _decimal_or_none(text) or Decimal('0')
    percent = _decimal_or_none(text.replace('%', ''))
    if percent is None:
        return Decimal('0')
    qty = _decimal_or_none(quantity)
    price = _decimal_or_none(unit_price)
    if qty is None or price is None:
        return Decimal('0')
    return qty * price * percent / Decimal('100')


def _sum_item_discounts(rows):
    """Total the per-line discounts of (discount, quantity, unit_price) rows."""
    total = Decimal('0')
    for raw, quantity, unit_price in rows:
        total += _item_discount_amount(raw, quantity, unit_price)
    # A percentage of a 4-decimal quantity carries a long tail; round to the
    # 2 decimals every money column on these models already uses.
    return total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def _all_details_dashboard(qs):
    # Ordering is meaningless inside an IN-subquery, and keeping it makes Django
    # drag the ORDER BY column into the DISTINCT select list
    # (SELECT DISTINCT RequisitionItem.id, Requisition.ref_no) — a wider sort
    # plus a Requisition join, repeated in every subquery below. Strip it once.
    lean = qs.order_by()
    # Every aggregate below scopes on the filtered item ids. Handing them the
    # queryset makes the database re-run (and re-materialise) that whole
    # filtered subquery once per aggregate — 7x per page load — and with a
    # search term that subquery is the expensive part. Pull the ids once and
    # pass a plain list instead. Above the cap an IN-list would get unwieldy,
    # but a result set that large only comes from a broad/unfiltered query,
    # where the subquery is cheap anyway — so fall back to it there.
    ID_CAP = 5000
    pairs = list(lean.values_list('id', 'requisit_id')[:ID_CAP + 1])
    if len(pairs) > ID_CAP:
        item_ids = lean.values('id')
        req_ids = lean.values('requisit_id')
        ri_agg = lean.values('id', 'requisit_id').aggregate(
            requisition_items=Count('id', distinct=True),
            requisitions=Count('requisit_id', distinct=True),
        )
    else:
        item_ids = [pk for pk, _ in pairs]
        # NULL requisit_id is dropped: `x IN (.., NULL)` never matches anyway,
        # and Count('requisit_id', distinct=True) likewise ignores NULLs.
        req_ids = sorted({rq for _, rq in pairs if rq is not None})
        ri_agg = {'requisition_items': len(item_ids),
                  'requisitions': len(req_ids)}
    cancelled_cp = ComparisonPrice.objects.filter(is_cancel=True).values('id')
    cpi = (ComparisonPriceItem.objects
           .filter(item_id__in=item_ids)
           .exclude(cp__in=cancelled_cp))
    cp_agg = cpi.aggregate(
        comparison_items=Count('id'),
        comparison_prices=Count('cp', distinct=True),
        distributors=Count('bidder__distributor', distinct=True),
    )
    po_agg = (PurchaseOrderItem.objects
              .filter(item_id__in=item_ids, po__is_cancel=False)
              .aggregate(po_items=Count('id'),
                         purchase_orders=Count('po', distinct=True)))
    po_item_discount = _sum_item_discounts(
        PurchaseOrderItem.objects
        .filter(item_id__in=item_ids, po__is_cancel=False)
        .values_list('discount', 'quantity', 'unit_price'))
    # Money totals: PurchaseOrder header (deduped, non-cancelled) ...
    # EXISTS rather than a reverse join + .distinct(): the join emitted one row
    # per PO item, and .distinct() then forced Django to wrap the aggregate in a
    # `SELECT DISTINCT <every PurchaseOrder column>` subquery just to dedupe the
    # headers back down. EXISTS keeps one row per PO to begin with, so the sums
    # are taken straight off the table.
    has_scoped_item = Exists(PurchaseOrderItem.objects
                             .filter(po=OuterRef('pk'), item_id__in=item_ids))
    po_money = (PurchaseOrder.objects
                .filter(has_scoped_item, is_cancel=False)
                .aggregate(total_price=Sum('total_price'),
                           total_after_discount=Sum('total_after_discount'),
                           vat=Sum('vat'),
                           amount=Sum('amount')))
    # ... plus the selected ComparisonPriceDistributor for comparisons that
    # stand on their own (a CP-stage row: not the source of any scoped PO).
    scoped_po_cp_ids = (PurchaseOrder.objects
                        .filter(has_scoped_item,
                                is_cancel=False, cp__isnull=False)
                        .values('cp'))
    cpd_money = (ComparisonPriceDistributor.objects
                 .filter(Exists(ComparisonPriceItem.objects
                                .filter(bidder=OuterRef('pk'),
                                        item_id__in=item_ids)),
                         is_select=True)
                 .exclude(cp__is_cancel=True)
                 .exclude(cp__in=scoped_po_cp_ids)
                 .aggregate(total_price=Sum('total_price'),
                            total_after_discount=Sum('total_after_discount'),
                            vat=Sum('vat'),
                            amount=Sum('amount')))

    def _tot(key):
        return (po_money[key] or 0) + (cpd_money[key] or 0)

    tp = _tot('total_price')
    tad = _tot('total_after_discount')
    return {
        'requisitions': ri_agg['requisitions'],
        'requisition_items': ri_agg['requisition_items'],
        # .values('id') keeps the DISTINCT on the PK instead of on every column
        # of the table (the filter is on a local column, so no row can be
        # duplicated and the two forms count the same set).
        'purchase_reqs': (PurchaseRequisition.objects
                          .filter(requisition_id__in=req_ids)
                          .values('id').distinct().count()),
        'comparison_prices': cp_agg['comparison_prices'],
        'comparison_items': cp_agg['comparison_items'],
        'distributors': cp_agg['distributors'],
        'purchase_orders': po_agg['purchase_orders'],
        'po_items': po_agg['po_items'],
        'po_total_price': tp,
        'po_discount': tp - tad,
        'po_item_discount': po_item_discount,
        'po_total_after_discount': tad,
        'po_vat': _tot('vat'),
        'amount': _tot('amount'),
    }


def _all_details_rows(items, search=None):
    if not items:
        return []

    # When the user searched by store name (or a CP/PO ref) the parent
    # RequisitionItem queryset is correctly narrowed, but the fan-out below emits
    # one row per bidder / per PurchaseOrderItem. For an item that matched ONLY
    # through a distributor/CP/PO relation, keep just the branches that actually
    # match so sibling bidders of the same comparison sheet don't leak in.
    term = (search or '').strip().lower()

    def _hay(*vals):
        return ' '.join(str(v) for v in vals if v not in (None, '')).lower()

    def _item_shared_match(ri):
        req = ri.requisit if ri.requisit_id else None
        name = req.name if req and req.name_id else None
        return term in _hay(
            getattr(req, 'ref_no', None),
            getattr(req, 'ma_ref_no', None),
            getattr(req, 'pr_ref_no', None),
            getattr(req, 'note', None),
            getattr(name, 'first_name', None),
            getattr(name, 'last_name', None),
            ri.product_name,
            ri.product_id,
            ri.machine,
            ri.description,
        )

    def _cpi_match(cpi):
        bidder = cpi.bidder if cpi.bidder_id else None
        dist = bidder.distributor if bidder and bidder.distributor_id else None
        cp = getattr(bidder, 'cp', None)
        return term in _hay(getattr(dist, 'name', None),
                            getattr(cp, 'ref_no', None))

    def _poi_match(poi):
        po = poi.po
        return term in _hay(
            getattr(getattr(po, 'distributor', None), 'name', None),
            getattr(po, 'ref_no', None),
            getattr(getattr(po, 'cp', None), 'ref_no', None),
            getattr(getattr(po, 'pr', None), 'ref_no', None),
        )

    item_ids = [ri.id for ri in items]
    req_ids = {ri.requisit_id for ri in items if ri.requisit_id}

    # MA attachments — the requisition carries only ma_id/ma_ref_no, so pull the
    # Maintenance rows once to expose ma_pdf on the chain-detail panel.
    ma_ids = {ri.requisit.ma_id for ri in items
              if ri.requisit_id and ri.requisit.ma_id}
    ma_by_id = ({m.id: m for m in
                 Maintenance.objects.filter(id__in=ma_ids)
                 .select_related('ma_type', 'repair_type', 'name',
                                 'approve_name', 'repair_name', 'distributor')}
                if ma_ids else {})

    poi_qs = (PurchaseOrderItem.objects
              .filter(item_id__in=item_ids)
              .exclude(po__is_cancel=True)
              .select_related('po', 'po__cp', 'po__pr', 'po__distributor',
                              'po__approver_status', 'po__credit', 'po__delivery', 'unit')
              .order_by('id'))
    cancelled_cp_ids = set(
        ComparisonPrice.objects.filter(is_cancel=True).values_list('id', flat=True)
    )
    cpi_qs = (ComparisonPriceItem.objects
              .filter(item_id__in=item_ids)
              .select_related('bidder', 'bidder__distributor', 'unit',
                              'bidder__cp')
              .order_by('id'))
    cpi_qs = [cpi for cpi in cpi_qs if cpi.cp not in cancelled_cp_ids]
    # Resolve the parent ComparisonPrice via the `cp` integer column (the link the
    # rest of the codebase uses); `bidder.cp` is only a fallback when `cp` is unset.
    cp_ids = {cpi.cp for cpi in cpi_qs if cpi.cp}
    cp_by_id = {c.id: c for c in ComparisonPrice.objects.filter(id__in=cp_ids)
                .select_related('approver_status', 'select_bidder', 'organizer')}

    def _cpi_cp(cpi):
        if cpi is None:
            return None
        if cpi.cp and cpi.cp in cp_by_id:
            return cp_by_id[cpi.cp]
        return getattr(cpi.bidder, 'cp', None) if cpi.bidder_id else None

    def _cpi_cp_id(cpi):
        cp = _cpi_cp(cpi)
        return cp.id if cp else None

    pr_qs = (PurchaseRequisition.objects
             .filter(requisition_id__in=req_ids)
             .select_related('approver_status', 'organizer', 'purchase_status',
                             'stockman_user', 'purchase_user', 'approver_user',
                             'branch_company')
             .order_by('id'))

    poi_by_item = defaultdict(list)
    for poi in poi_qs:
        poi_by_item[poi.item_id].append(poi)
    cpi_by_item = defaultdict(list)
    for cpi in cpi_qs:
        cpi_by_item[cpi.item_id].append(cpi)
    prs_by_req = defaultdict(list)
    for pr in pr_qs:
        prs_by_req[pr.requisition_id].append(pr)

    rows = []
    for ri in items:
        prs = prs_by_req.get(ri.requisit_id, [])
        ma = ma_by_id.get(ri.requisit.ma_id) if ri.requisit_id else None
        item_pois = poi_by_item.get(ri.id, [])
        item_cpis = cpi_by_item.get(ri.id, [])
        if term and not _item_shared_match(ri):
            narrowed_pois = [p for p in item_pois if _poi_match(p)]
            narrowed_cpis = [c for c in item_cpis if _cpi_match(c)]
            # Only narrow when the term actually hit a branch; otherwise the
            # match came from a relation we don't mirror here — leave the row
            # intact rather than dropping it entirely.
            if narrowed_pois or narrowed_cpis:
                item_pois, item_cpis = narrowed_pois, narrowed_cpis
        rq_created = ri.requisit.created if ri.requisit_id else ri.created
        # index this item's CP items by their CP id, to pair with a PO's cp
        cpi_by_cp = {}
        # every bidder on a CP (for this item), so the ร้านค้า column can list
        # all shops that were compared, not just the paired/selected one.
        cpis_by_cp_all = defaultdict(list)
        for cpi in item_cpis:
            key = _cpi_cp_id(cpi)
            if key is None:
                continue
            cpis_by_cp_all[key].append(cpi)
            prev = cpi_by_cp.get(key)
            cpi_sel = bool(cpi.bidder and cpi.bidder.is_select)
            prev_sel = bool(prev and prev.bidder and prev.bidder.is_select)
            if prev is None or (not prev_sel and cpi_sel):
                cpi_by_cp[key] = cpi

        def _cp_distributors(cp_id):
            seen, out = set(), []
            for c in cpis_by_cp_all.get(cp_id, []):
                bidder = c.bidder if c.bidder_id else None
                dist = bidder.distributor if bidder and bidder.distributor_id else None
                if not dist or dist.id in seen:
                    continue
                seen.add(dist.id)
                out.append({'distributor': dist,
                            'is_selected': bool(bidder and bidder.is_select)})
            return out

        # PO rows — one per PurchaseOrderItem. A comparison is shown on a PO row
        # ONLY when that PO was generated from it (po.cp matches); comparisons
        # that stand on their own branch get their own CP rows below.
        consumed_cp_ids = set()
        for poi in item_pois:
            po = poi.po
            cpi = cpi_by_cp.get(po.cp_id) if po and po.cp_id else None
            if po and po.cp_id and po.distributor_id:
                for c in item_cpis:
                    if (c.bidder_id and c.bidder
                            and _cpi_cp_id(c) == po.cp_id
                            and c.bidder.distributor_id == po.distributor_id):
                        cpi = c
                        break
            if po and po.cp_id:
                consumed_cp_ids.add(po.cp_id)
            cp = po.cp if po and po.cp_id else None
            cpd = cpi.bidder if cpi else None
            distributor = (po.distributor if po and po.distributor_id
                           else (cpd.distributor if cpd else None))
            rows.append({
                'requisition': ri.requisit,
                'maintenance': ma,
                'item': ri,
                'purchase_reqs': prs,
                'comparison_price': cp,
                'comparison_item': cpi,
                'distributor': distributor,
                'cp_distributors': _cp_distributors(po.cp_id) if po and po.cp_id else [],
                'is_selected_distributor': bool(cpd and cpd.is_select),
                'purchase_order': po,
                'po_item': poi,
                'stage': 'PO',
                'amount': poi.price,
                'created': rq_created,
                'stage_date': (po.created if po else rq_created),
            })

        # CP rows — every comparison item for this RequisitionItem that a PO row
        # above did not already represent (its own procurement branch).
        cp_source = [c for c in item_cpis if _cpi_cp_id(c) not in consumed_cp_ids]
        for cpi in cp_source:
            cpd = cpi.bidder
            cp = _cpi_cp(cpi)
            rows.append({
                'requisition': ri.requisit,
                'maintenance': ma,
                'item': ri,
                'purchase_reqs': prs,
                'comparison_price': cp,
                'comparison_item': cpi,
                'distributor': cpd.distributor if cpd else None,
                'cp_distributors': _cp_distributors(_cpi_cp_id(cpi)),
                'is_selected_distributor': bool(cpd and cpd.is_select),
                'purchase_order': None,
                'po_item': None,
                'stage': 'CP',
                'amount': cpi.price,
                'created': rq_created,
                'stage_date': (cp.created if cp else (cpi.created or rq_created)),
            })

        if not item_pois and not cp_source:
            rows.append({
                'requisition': ri.requisit,
                'maintenance': ma,
                'item': ri,
                'purchase_reqs': prs,
                'comparison_price': None,
                'comparison_item': None,
                'distributor': None,
                'cp_distributors': [],
                'is_selected_distributor': False,
                'purchase_order': None,
                'po_item': None,
                'stage': 'PR' if prs else 'RQ',
                'amount': None,
                'created': rq_created,
                'stage_date': (prs[0].created if prs else rq_created),
            })

    def _row_sort_key(r):
        # Order strictly by the row's own stage date, latest first. Normalise
        # datetime -> date so values from different stages compare cleanly;
        # rows without a stage date sort last.
        sd = r['stage_date']
        sd = getattr(sd, 'date', lambda: sd)() if hasattr(sd, 'date') else sd
        return sd if sd is not None else date.min

    rows.sort(key=_row_sort_key, reverse=True)
    return rows


def _all_details_export_queryset(request):
    """The full (unpaginated) filtered RequisitionItem queryset for the
    all-details report — shared by the on-screen report and the Excel export so
    both honour the same search/stage filter."""
    company_in = findCompanyIn(request)
    base = (RequisitionItem.objects
            .filter(requisit__branch_company__code__in=company_in)
            .select_related('requisit', 'requisit__name', 'requisit__section', 'product',
                            'requisit__urgency', 'requisit__rq_type', 'requisit__car')
            .order_by('-requisit__ref_no', '-id'))
    myFilter = AllDetailsFilter(request.GET, queryset=base)
    return myFilter.qs.distinct()


def viewAllDetailsReportExport(request):
    """Export the all-details procurement report to a single flat .xlsx sheet,
    one spreadsheet row per report row, with every MA / RQ / PR / CP / PO field
    flattened side by side. Respects the currently applied filter."""
    active = request.session.get('company_code', 'ALL')
    qs = _all_details_export_queryset(request)
    rows = _all_details_rows(list(qs), request.GET.get('search'))

    def _u(user):
        if not user:
            return ''
        return user.get_full_name() or user.username

    def _d(value):
        try:
            return value.strftime('%d/%m/%Y') if value else ''
        except AttributeError:
            return str(value) if value else ''

    def _s(value):
        return '' if value in (None, '') else str(value)

    def _dash(value):
        """Mirror the template's ``|default:"-"`` — show '-' for empty values."""
        return _s(value) or '-'

    def _qty(quantity, unit_name):
        """Mirror the template's ``{{ qty|default:"-" }} {{ unit|default:"" }}``."""
        return (_dash(quantity) + (' ' + str(unit_name) if unit_name else '')).strip()

    # ----- per-panel guards, matching the {% if %} conditions in chain-detail -----
    def _ma_on(r):
        q = r['requisition']
        return bool(q and q.ma_ref_no)

    def _ma(r):
        return r['maintenance'] if _ma_on(r) else None

    # ==== columns: 1:1 with the chain-detail panels in viewAllDetails.html ====
    columns = [
        # ---- visible table row ----
        ('เอกสาร: MA', lambda r: _s(r['requisition'].ma_ref_no) if r['requisition'] else ''),
        ('เอกสาร: RQ', lambda r: _dash(r['requisition'].ref_no) if r['requisition'] else '-'),
        ('เอกสาร: PR', lambda r: ', '.join(pr.ref_no for pr in r['purchase_reqs'] if pr.ref_no) or '-'),
        ('เอกสาร: CP', lambda r: _dash(r['comparison_price'].ref_no) if r['comparison_price'] else '-'),
        ('เอกสาร: PO', lambda r: _dash(r['purchase_order'].ref_no) if r['purchase_order'] else '-'),
        ('ขั้นตอน', lambda r: r['stage']),
        ('วันที่ล่าสุด', lambda r: _d(r['stage_date'])),
        ('ผู้ขอเบิก', lambda r: _u(r['requisition'].name) if r['requisition'] else '-'),
        ('แผนก', lambda r: _dash(r['requisition'].section.name) if r['requisition'] and r['requisition'].section_id else '-'),
        ('รายการ', lambda r: _dash(r['item'].product_name)),
        ('รายละเอียด (PO)', lambda r: _s(r['po_item'].description) if r['po_item'] else ''),
        ('ใช้ในระบบงาน (ใบเบิก)', lambda r: _dash(r['item'].machine)),
        ('หมายเหตุ (ใบเบิก)', lambda r: _dash(r['requisition'].note) if r['requisition'] and r['requisition'].note else '-'),
        ('ร้านค้า', lambda r: (_dash(r['distributor'].name) if r['distributor'] else '-') + (' เลือก' if r['is_selected_distributor'] else '')),
        ('จำนวน × ราคาต่อหน่วย (จำนวน)', lambda r: _s(r['po_item'].quantity) if r['po_item'] else '-'),
        ('จำนวน × ราคาต่อหน่วย (ราคาต่อหน่วย)', lambda r: _s(r['po_item'].unit_price) if r['po_item'] else '-'),
        ('รวมเป็นเงิน', lambda r: '-' if r['amount'] is None else float(r['amount'])),
        # ---- MA : ใบแจ้งซ่อม ----
        ('MA เลขที่ใบแจ้งซ่อม', lambda r: _s(r['requisition'].ma_ref_no) if _ma_on(r) else ''),
        ('MA รถ/เครื่องจักร', lambda r: ((r['requisition'].car.name if r['requisition'].car_id else '') or _s(r['item'].machine) or '-') if _ma_on(r) else ''),
        ('MA วันที่แจ้งซ่อม', lambda r: (_d(_ma(r).created) or '-') if _ma(r) else ''),
        ('MA ประเภทใบแจ้งซ่อม', lambda r: _dash(_ma(r).ma_type.name if _ma(r) and _ma(r).ma_type_id else None) if _ma(r) else ''),
        ('MA ประเภทการซ่อม', lambda r: _dash(_ma(r).repair_type.name if _ma(r) and _ma(r).repair_type_id else None) if _ma(r) else ''),
        ('MA ผู้แจ้งซ่อม', lambda r: (_u(_ma(r).name) or '-') if _ma(r) else ''),
        ('MA อาการเสีย', lambda r: _dash(_ma(r).broke_reason) if _ma(r) else ''),
        ('MA สภาพรถ', lambda r: _dash(_ma(r).car_state) if _ma(r) else ''),
        ('MA เลขไมล์/ชม.', lambda r: _dash(_ma(r).mile) if _ma(r) else ''),
        ('MA สถานที่ซ่อม', lambda r: _dash(_ma(r).location) if _ma(r) else ''),
        ('MA เริ่มดำเนินการ', lambda r: (_d(_ma(r).start_rp) or '-') if _ma(r) else ''),
        ('MA กำหนดเสร็จ', lambda r: (_d(_ma(r).end_rp) or '-') if _ma(r) else ''),
        ('MA สถานะอนุมัติซ่อม', lambda r: _dash(_ma(r).approve_status) if _ma(r) else ''),
        ('MA ผู้อนุมัติซ่อม', lambda r: (_u(_ma(r).approve_name) or '-') if _ma(r) else ''),
        ('MA ช่างซ่อม', lambda r: (_u(_ma(r).repair_name) or '-') if _ma(r) else ''),
        ('MA ผู้รับเหมา/ร้าน', lambda r: _dash(_ma(r).distributor.name if _ma(r) and _ma(r).distributor_id else None) if _ma(r) else ''),
        ('MA รายละเอียด', lambda r: _s(_ma(r).detail) if _ma(r) else ''),
        # ---- RQ : ใบขอเบิก ----
        ('RQ เลขที่', lambda r: _dash(r['requisition'].ref_no) if r['requisition'] else ''),
        ('RQ วันที่สร้าง', lambda r: (_d(r['requisition'].created) or '-') if r['requisition'] else ''),
        ('RQ วันที่ต้องการ', lambda r: (_d(r['item'].desired_date or r['requisition'].desired_date) or '-') if r['requisition'] else ''),
        ('RQ ความเร่งด่วน', lambda r: _dash(r['requisition'].urgency.name if r['requisition'].urgency_id else None) if r['requisition'] else ''),
        ('RQ ประเภท', lambda r: _dash(r['requisition'].rq_type.name if r['requisition'].rq_type_id else None) if r['requisition'] else ''),
        ('RQ รถ/เครื่องจักร', lambda r: ((r['requisition'].car.name if r['requisition'].car_id else r['item'].machine) or '-') if r['requisition'] else ''),
        ('RQ ผู้ขอเบิก', lambda r: _u(r['requisition'].name) if r['requisition'] else ''),
        ('RQ แผนก', lambda r: _dash(r['requisition'].section.name if r['requisition'].section_id else None) if r['requisition'] else ''),
        ('RQ จำนวนขอเบิก', lambda r: _qty(r['item'].quantity, r['item'].unit) if r['requisition'] else ''),
        ('RQ หมายเหตุ', lambda r: _s(r['requisition'].note) if r['requisition'] else ''),
        # ---- PR : ใบขอซื้อ ----
        ('PR เลขที่', lambda r: ', '.join(pr.ref_no for pr in r['purchase_reqs'] if pr.ref_no) or '-'),
        ('PR วันที่สร้าง', lambda r: (_d(r['purchase_reqs'][0].created) or '-') if r['purchase_reqs'] else ''),
        ('PR พัสดุ (ผู้รับเรื่อง)', lambda r: (_u(r['purchase_reqs'][0].stockman_user) or '-') if r['purchase_reqs'] else ''),
        ('PR ฝ่ายจัดซื้อ', lambda r: (_u(r['purchase_reqs'][0].purchase_user) or '-') if r['purchase_reqs'] else ''),
        ('PR สถานะจัดซื้อ', lambda r: _dash(getattr(r['purchase_reqs'][0].purchase_status, 'name', None)) if r['purchase_reqs'] else ''),
        ('PR ผู้อนุมัติ', lambda r: (_u(r['purchase_reqs'][0].approver_user) or '-') if r['purchase_reqs'] else ''),
        ('PR วันที่อนุมัติ', lambda r: (_d(r['purchase_reqs'][0].approver_update) or '-') if r['purchase_reqs'] else ''),
        ('PR ซื้อครบแล้ว', lambda r: ('ใช่' if r['purchase_reqs'][0].is_complete else 'ยัง') if r['purchase_reqs'] else ''),
        ('PR ขออนุมัติใหม่', lambda r: ('ใช่' if r['purchase_reqs'][0].is_re_approve else '') if r['purchase_reqs'] else ''),
        ('PR หมายเหตุ', lambda r: _s(r['purchase_reqs'][0].note) if r['purchase_reqs'] else ''),
        # ---- CP : ใบเปรียบเทียบราคา ----
        ('CP เลขที่', lambda r: _dash(r['comparison_price'].ref_no) if r['comparison_price'] else ''),
        ('CP วันที่สร้าง', lambda r: (_d(r['comparison_price'].created) or '-') if r['comparison_price'] else ''),
        ('CP สถานะอนุมัติ', lambda r: _dash(r['comparison_price'].approver_status.name if r['comparison_price'].approver_status_id else None) if r['comparison_price'] else ''),
        ('CP ผู้จัดทำ', lambda r: (_u(r['comparison_price'].organizer) or '-') if r['comparison_price'] else ''),
        ('CP ร้านที่เลือก', lambda r: _dash(r['comparison_price'].select_bidder.name if r['comparison_price'].select_bidder_id else None) if r['comparison_price'] else ''),
        ('CP ยี่ห้อ', lambda r: _dash(r['comparison_item'].brand) if r['comparison_item'] else ''),
        ('CP จำนวน', lambda r: _qty(r['comparison_item'].quantity, r['comparison_item'].unit.name if r['comparison_item'].unit_id else '') if r['comparison_item'] else ''),
        ('CP ราคา/หน่วย', lambda r: _dash(r['comparison_item'].unit_price) if r['comparison_item'] else ''),
        ('CP ส่วนลด', lambda r: _dash(r['comparison_item'].discount) if r['comparison_item'] else ''),
        ('CP รวมเป็นเงิน', lambda r: _dash(r['comparison_item'].price) if r['comparison_item'] else ''),
        ('CP หมายเหตุ', lambda r: _s(r['comparison_price'].note) if r['comparison_price'] else ''),
        # ---- PO : ใบสั่งซื้อ ----
        ('PO เลขที่', lambda r: _dash(r['purchase_order'].ref_no) if r['purchase_order'] else ''),
        ('PO วันที่สร้าง', lambda r: (_d(r['purchase_order'].created) or '-') if r['purchase_order'] else ''),
        ('PO สถานะอนุมัติ', lambda r: _dash(r['purchase_order'].approver_status.name if r['purchase_order'].approver_status_id else None) if r['purchase_order'] else ''),
        ('PO วันที่อนุมัติ', lambda r: (_d(r['purchase_order'].approver_update) or '-') if r['purchase_order'] else ''),
        ('PO ร้านค้า', lambda r: ((_dash(r['distributor'].name) if r['distributor'] else '-') + (' ✓' if r['is_selected_distributor'] else '')) if r['purchase_order'] else ''),
        ('PO เครดิต', lambda r: _dash(r['purchase_order'].credit.name if r['purchase_order'].credit_id else None) if r['purchase_order'] else ''),
        ('PO การจัดส่ง', lambda r: _dash(r['purchase_order'].delivery.name if r['purchase_order'].delivery_id else None) if r['purchase_order'] else ''),
        ('PO จำนวน', lambda r: _qty(r['po_item'].quantity, r['po_item'].unit.name if r['po_item'].unit_id else '') if r['po_item'] else ''),
        ('PO ราคา/หน่วย', lambda r: _dash(r['po_item'].unit_price) if r['po_item'] else ''),
        ('PO ส่วนลดสินค้า', lambda r: _dash(r['po_item'].discount) if r['po_item'] else ''),
        ('PO รวมรายการ', lambda r: _dash(r['po_item'].price) if r['po_item'] else ''),
        ('PO รวมเป็นเงิน', lambda r: _dash(r['purchase_order'].total_price) if r['purchase_order'] else ''),
        ('PO ส่วนลดท้ายบิล', lambda r: _dash(r['purchase_order'].discount) if r['purchase_order'] else ''),
        ('PO ภาษี', lambda r: _dash(r['purchase_order'].vat) if r['purchase_order'] else ''),
        ('PO จำนวนเงินทั้งสิ้น', lambda r: _dash(r['purchase_order'].amount) if r['purchase_order'] else ''),
        ('PO รับของแล้ว', lambda r: (
            ('ใช่ (%s)' % _d(r['purchase_order'].receive_update)) if r['purchase_order'].is_receive
            else ('ยัง' + (' (กำหนด %s)' % _d(r['purchase_order'].due_receive_update)
                           if r['purchase_order'].due_receive_update else ''))
        ) if r['purchase_order'] else ''),
        ('PO หมายเหตุ', lambda r: _s(r['purchase_order'].note) if r['purchase_order'] else ''),
    ]

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = 'AllDetails'
    sheet.append([label for label, _ in columns])
    for cell in next(sheet.iter_rows(min_row=1, max_row=1)):
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    for r in rows:
        out = []
        for _, getter in columns:
            try:
                out.append(getter(r))
            except Exception:
                out.append('')
        sheet.append(out)
    for column_cells in sheet.columns:
        letter = column_cells[0].column_letter
        max_length = max((len(str(c.value)) for c in column_cells if c.value is not None), default=0)
        sheet.column_dimensions[letter].width = min(max_length + 2, 50)

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=All_Details_Report_({active}).xlsx'
    workbook.save(response)
    return response


def viewPOItemReport(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    data = PurchaseOrderItem.objects.filter(po__approver_status = 2, po__branch_company__code__in = company_in, po__is_cancel = False).order_by('-po__created')

    #กรองข้อมูล
    myFilter = PurchaseOrderItemFilter(request.GET, queryset = data)
    #dropdown ค่าแนะนำของช่องกรอง (?_suggest=...) ดึงจากเอกสารของหน้านี้
    suggest = filter_suggest_response(request, myFilter)
    if suggest:
        return suggest
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
        'po_item':dataPage,
        'filter':myFilter,
        'rp_poi_page': "tab-active",
        'rp_poi_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "report/viewPOItem.html", context)

def viewRateDistributorReport(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    #data = RateDistributor.objects.filter(po__branch_company__code__in = company_in, grade__isnull = False)
    rd = RateDistributor.objects.filter(po__branch_company__code__in = company_in).values('distributor__id')
    data = Distributor.objects.filter(id__in = rd).values('id', 'name', 'address')

    #กรองข้อมูล
    #myFilter = RateDistributorFilter(request.GET, queryset = data)
    myFilter = DistributorFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
        'ds':dataPage,
        'filter':myFilter,
        'rp_rd_page': "tab-active",
        'rp_rd_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "report/viewRD.html", context)

def showRateDistributor(request, pk):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    distributor = Distributor.objects.get(id = pk)
    
    #ประเมินร้านค้า
    rate_counsel = RateDistributor.objects.filter(~Q(counsel = ""), distributor__id = pk, counsel__isnull = False, po__branch_company__code__in = company_in).values('counsel','organizer_user__first_name','organizer_user__last_name','organizer_update').order_by('-id')[:5]
    #นับเฉพาะรายการที่คำนวนคะแนนรวมแล้ว (total_rate คำนวนตอนรับของ) ให้ตรงกับค่าเฉลี่ย avg_total_rate
    num_grade_all = RateDistributor.objects.filter(distributor__id = pk, po__branch_company__code__in = company_in, total_rate__isnull = False).count()
    ratings = RateDistributor.objects.filter(distributor__id = pk, po__branch_company__code__in = company_in).aggregate(avg_total_rate = Avg('total_rate'),  avg_price_rate = Avg('price_rate'), avg_quantity_rate = Avg('quantity_rate'), avg_duration_rate = Avg('duration_rate'), avg_service_rate = Avg('service_rate'), avg_safety_rate = Avg('safety_rate'))

    rd_data = RateDistributor.objects.filter(distributor__id = pk, po__branch_company__code__in = company_in).order_by('-po__created')
    
    paginator = Paginator(rd_data, 10)
    page_number = request.GET.get('page')
    po_rd = paginator.get_page(page_number)

    context = {
        'rp_rd_page': "tab-active",
        'rp_rd_show': "show",
        'rate_counsel':rate_counsel,
        'num_grade_all':num_grade_all,
        'ratings':ratings,
        'distributor':distributor,
        'po_rd':po_rd,
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, "rateDistributor/showRateDistributor.html", context)



def cal_days_between_nagative(day1, day2):
    strDate = None

    d1 = normalize_to_ad(day1)
    d2 = normalize_to_ad(day2)

    if d1 and d2:
        strDate = str((d2 - d1).days) + " วัน"
    return strDate

def normalize_datetime(value):
    if value is None:
        return None
    #date ธรรมดาไม่มี utcoffset() จึงต้องเช็ค datetime ก่อนเรียก is_aware
    if hasattr(value, 'utcoffset') and is_aware(value):
        value = make_naive(value)  #Convert to naive datetime
    return value.strftime('%Y-%m-%d')  #Format as string

def exportExcelPOToExpress(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    po_q = Q(approver_status = 2, is_cancel = False)

    #ถ้ามีสิทธิดูรายงานของบริษัททั้งหมด ในแท็ป ALL จะดึงรายงานของทุกๆบริษัทมา
    if  is_view_report_all(request.user) and active == 'ALL':
        pass
    else:
        po_q &=Q(branch_company__code__in = company_in)

    #กรอง PO ด้วย filter ชุดเดียวกับหน้ารายงาน แล้วดึงรายการสินค้าทั้งหมดของ PO ที่ผ่านการกรอง
    myFilter = PurchaseOrderFilter(request.GET, queryset = PurchaseOrder.objects.filter(po_q))
    po_qs = myFilter.qs.distinct()

    queryset = PurchaseOrderItem.objects.filter(po__in = po_qs).order_by('po__id')

    rows = list(queryset.annotate(
        save_price=Case(
            When(po__vat_type_id=1, then=F('po__total_price') - (F('po__total_after_discount') + F('po__vat'))),
            When(po__vat_type_id=0, then=F('po__total_price') - F('po__total_after_discount')),
            When(po__vat_type_id=2, then=F('po__total_price') - F('po__total_after_discount')),
        ),
        car_name_code=Concat('item__requisit__car__name', 'item__requisit__car__code'),
        machine_display=Case(
            When(~Q(car_name_code=''), then='car_name_code'),
            default='item__machine',
        ),
    ).values(
        'po__ref_no', 'po__created', 'po__branch_company__code', 'po__branch_company__name',
        'po__distributor', 'po__distributor__name', 'item__requisit__expense_dept__name',
        'po__due_receive_update', 'po__receive_update', 'po__credit__name', 'po__vat_type__id',
        'po__discount', 'po__total_after_discount', 'po__vat', 'po__amount',
        'po__stockman_user__first_name', 'po__cp__amount_diff', 'save_price',
        'item__requisit__pr_ref_no', 'item__requisit', 'item__product__id',
        'item__product__name', 'item__product__category__name',
        'quantity', 'unit_price', 'discount', 'price',
        'machine_display', 'item__desired_date', 'item__urgency',
        'po__id',
    ))
    if not rows:
        return HttpResponse("No data to export.")

    requisition_ids = {r['item__requisit'] for r in rows if r['item__requisit'] is not None}
    pr_approval_map = dict(
        PurchaseRequisition.objects.filter(requisition_id__in=requisition_ids)
        .values_list('requisition_id', 'approver_update')
    ) if requisition_ids else {}

    data1 = {
        'เลขที่': [r['po__ref_no'] for r in rows],
        'วันที่': [r['po__created'] for r in rows],
        'รหัสบริษัท': [r['po__branch_company__code'] for r in rows],
        'บริษัท': [r['po__branch_company__name'] for r in rows],
        'รหัสผู้จำหน่าย': [r['po__distributor'] for r in rows],
        'ผู้จำหน่าย': [r['po__distributor__name'] for r in rows],
        'แผนกคชจ.': [r['item__requisit__expense_dept__name'] for r in rows],
        'วันที่กำหนดรับของ': [r['po__due_receive_update'] for r in rows],
        'รับของวันที่': [r['po__receive_update'] for r in rows],
        'เครดิต': [r['po__credit__name'] for r in rows],
        'V': [r['po__vat_type__id'] for r in rows],
        'ส่วนลดท้ายบิล': [r['po__discount'] for r in rows],
        'มูลค่าสินค้า': [r['po__total_after_discount'] for r in rows],
        'VAT.': [r['po__vat'] for r in rows],
        'รวมทั้งสิ้น': [r['po__amount'] for r in rows],
        'ผู้สั่งสินค้า': [r['po__stockman_user__first_name'] for r in rows],
        'ราคาส่วนต่างใบเปรียบเทียบ': [r['po__cp__amount_diff'] for r in rows],
        'ราคาที่ประหยัดได้': [r['save_price'] for r in rows],
        'เลขที่ใบขอซื้อ': [r['item__requisit__pr_ref_no'] for r in rows],
        'วันที่อนุมัติใบขอซื้อ': [
            normalize_datetime(pr_approval_map.get(r['item__requisit']))
            for r in rows
        ],
        'รหัสสินค้า': [r['item__product__id'] for r in rows],
        'รายการสินค้า': [r['item__product__name'] for r in rows],
        'กลุ่มสินค้า': [r['item__product__category__name'] for r in rows],
        'จำนวน': [r['quantity'] for r in rows],
        'ราคาต่อหน่วย': [r['unit_price'] for r in rows],
        'ส่วนลด': [r['discount'] for r in rows],
        'ราคารวม': [r['price'] for r in rows],
        'ใช้ในระบบงาน': [r['machine_display'] for r in rows],
        'วันที่ต้องการ': [r['item__desired_date'] for r in rows],
        'ระดับความเร่งด่วน': [r['item__urgency'] for r in rows],
        'ระยะเวลาในการซื้อ': [
            cal_days_between_nagative(r['po__receive_update'], r['item__desired_date'])
            for r in rows
        ],
        'ความล่าช้าในการรับของ': [
            cal_days_between_nagative(r['po__receive_update'], r['po__due_receive_update'])
            for r in rows
        ],
    }

    df1 = pd.DataFrame(data1)

    distinct_po_rows = list(queryset.values(
        'po__id', 'po__total_after_discount', 'po__vat', 'po__amount',
    ).distinct())
    data2 = {
        'เลขที่': 'รวมทั้งสิ้น',
        'วันที่': [len(distinct_po_rows)],
        'บริษัท': 'ใบ',
        'รหัสผู้จำหน่าย': '',
        'ผู้จำหน่าย': '',
        'วันที่กำหนดรับของ': '',
        'รับของวันที่': '',
        'เครดิต': '',
        'V': '',
        'ส่วนลดท้ายบิล': '',
        'มูลค่าสินค้า': [sum((r['po__total_after_discount'] or 0) for r in distinct_po_rows)],
        'VAT.': [sum((r['po__vat'] or 0) for r in distinct_po_rows)],
        'รวมทั้งสิ้น': [sum((r['po__amount'] or 0) for r in distinct_po_rows)],
    }

    df2 = pd.DataFrame(data2, index=[0])

    data3 = {"เลขที่": ['ระดับความเร่งด่วน', '', '', ''], "วันที่": ['1 = A', '2 = B', '3 = C', '4 = D'], "บริษัท": ['ภายใน 48 ชม.', '3-5 วัน', '7 วัน', '15 วัน']}
    df3 = pd.DataFrame(data3, index=[0, 1, 2, 3])

    data4 = {"เลขที่": ['ระยะเวลาในการซื้อ คือ วันที่ต้องการเทียบกับรับของวันที่', '', ''], "วันที่": ['น้อยกว่า 0', 'เท่ากับ 0', 'มากกว่า 0'], "บริษัท": ['รับของช้ากว่าวันที่ต้องการ', 'รับของตรงกับวันที่ต้องการ', 'รับของเร็วกว่าวันที่ต้องการ']}
    df4 = pd.DataFrame(data4, index=[0, 1, 2])

    data5 = {"เลขที่": ['ความล่าช้าในการรับของ คือ วันที่กำหนดรับของเทียบกับรับของวันที่', '', ''], "วันที่": ['น้อยกว่า 0', 'เท่ากับ 0', 'มากกว่า 0'], "บริษัท": ['รับของช้ากว่าวันที่กำหนดรับของ', 'รับของตรงกับวันที่กำหนดรับของ', 'รับของเร็วกว่าวันที่ต้องการ']}
    df5 = pd.DataFrame(data5, index=[0, 1, 2])

    result = pd.concat([df1, df2, df3, df4, df5])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=PO_to_Express_Report_({active}).xlsx'

    with pd.ExcelWriter(response, engine='xlsxwriter', engine_kwargs={'options': {'strings_to_numbers': True}}) as writer:
        result.to_excel(writer, index=False, sheet_name='EXPRESS')

    return response

def exportExcelPO(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    my_q = Q(approver_status = 2, is_cancel = False)

    #ถ้ามีสิทธิดูรายงานของบริษัททั้งหมด ในแท็ป ALL จะดึงรายงานของทุกๆบริษัทมา
    if  is_view_report_all(request.user) and active == 'ALL':
        pass
    else:
        my_q &=Q(branch_company__code__in = company_in)

    #กรองด้วย filter ชุดเดียวกับหน้ารายงาน เพื่อให้ Excel ตรงกับผลที่กรองบนหน้าเว็บทุก field
    myFilter = PurchaseOrderFilter(request.GET, queryset = PurchaseOrder.objects.filter(my_q))
    queryset = myFilter.qs.distinct().order_by('amount', 'id')#ใส่ distinct เพราะ filter ผ่าน purchaseorderitem ทำให้เบิ้ลรายการตาม items

    po_rows = list(queryset.annotate(
        save_price=Case(
            When(vat_type_id=1, then=F('total_price') - (F('total_after_discount') + F('vat'))),
            When(vat_type_id=0, then=F('total_price') - F('total_after_discount')),
            When(vat_type_id=2, then=F('total_price') - F('total_after_discount')),
        )
    ).values(
        'id', 'ref_no', 'created', 'branch_company__code', 'branch_company__name',
        'distributor', 'distributor__name', 'due_receive_update', 'receive_update',
        'credit__name', 'vat_type_id', 'discount', 'total_after_discount', 'vat', 'amount',
        'stockman_user__first_name', 'cp__amount_diff', 'save_price',
    ))
    if not po_rows:
        return HttpResponse("No data to export.")

    po_ids = [row['id'] for row in po_rows]

    #discount เป็นข้อความ (บาท หรือ %) ใช้ Sum ใน database ไม่ได้ เพราะจะแปลง "10%" เป็น 10 บาท
    item_discount_rows = defaultdict(list)
    for po_id, raw, quantity, unit_price in PurchaseOrderItem.objects.filter(po_id__in=po_ids).values_list(
        'po_id', 'discount', 'quantity', 'unit_price'
    ):
        item_discount_rows[po_id].append((raw, quantity, unit_price))
    item_discount_map = {po_id: _sum_item_discounts(rows) for po_id, rows in item_discount_rows.items()}

    po_items_grouped = {}
    for row in PurchaseOrderItem.objects.filter(po_id__in=po_ids).annotate(
        car_name_code=Concat('item__requisit__car__name', 'item__requisit__car__code'),
        machine=Case(
            When(~Q(car_name_code=''), then='car_name_code'),
            default='item__machine',
        ),
    ).values(
        'po_id',
        'item__requisit__pr_ref_no',
        'item__requisit',
        'item__product__id',
        'item__product__name',
        'machine',
        'item__desired_date',
        'item__urgency',
    ):
        po_id = row['po_id']
        if po_id not in po_items_grouped:
            po_items_grouped[po_id] = {
                'pr_ref_no': None,
                'requisition_id': None,
                'product_ids': [],
                'product_names': [],
                'machines': [],
                'desired_dates': [],
                'urgencies': [],
                'first_desired_date': None,
            }
        g = po_items_grouped[po_id]
        if g['pr_ref_no'] is None:
            g['pr_ref_no'] = row['item__requisit__pr_ref_no']
        if g['requisition_id'] is None:
            g['requisition_id'] = row['item__requisit']
        if g['first_desired_date'] is None:
            g['first_desired_date'] = row['item__desired_date']
        for key, val in (
            ('product_ids', row['item__product__id']),
            ('product_names', row['item__product__name']),
            ('machines', row['machine']),
            ('desired_dates', row['item__desired_date']),
            ('urgencies', row['item__urgency']),
        ):
            if val is not None and val not in g[key]:
                g[key].append(val)

    requisition_ids = {
        g['requisition_id']
        for g in po_items_grouped.values()
        if g['requisition_id'] is not None
    }
    pr_approval_map = dict(
        PurchaseRequisition.objects.filter(requisition_id__in=requisition_ids)
        .values_list('requisition_id', 'approver_update')
    ) if requisition_ids else {}

    empty_items = {
        'pr_ref_no': None,
        'product_ids': [],
        'product_names': [],
        'machines': [],
        'desired_dates': [],
        'urgencies': [],
        'first_desired_date': None,
        'requisition_id': None,
    }

    data1 = {
        'เลขที่': [r['ref_no'] for r in po_rows],
        'วันที่': [r['created'] for r in po_rows],
        'รหัสบริษัท': [r['branch_company__code'] for r in po_rows],
        'บริษัท': [r['branch_company__name'] for r in po_rows],
        'รหัสผู้จำหน่าย': [r['distributor'] for r in po_rows],
        'ผู้จำหน่าย': [r['distributor__name'] for r in po_rows],
        'วันที่กำหนดรับของ': [r['due_receive_update'] for r in po_rows],
        'รับของวันที่': [r['receive_update'] for r in po_rows],
        'เครดิต': [r['credit__name'] for r in po_rows],
        'V': [r['vat_type_id'] for r in po_rows],
        'รวมส่วนลดสินค้า': [item_discount_map.get(r['id']) for r in po_rows],
        'ส่วนลดท้ายบิล': [r['discount'] for r in po_rows],
        'มูลค่าสินค้า': [r['total_after_discount'] for r in po_rows],
        'VAT.': [r['vat'] for r in po_rows],
        'รวมทั้งสิ้น': [r['amount'] for r in po_rows],
        'ผู้สั่งสินค้า': [r['stockman_user__first_name'] for r in po_rows],
        'ราคาส่วนต่างใบเปรียบเทียบ': [r['cp__amount_diff'] for r in po_rows],
        'ราคาที่ประหยัดได้': [r['save_price'] for r in po_rows],
        'เลขที่ใบขอซื้อ': [po_items_grouped.get(r['id'], empty_items)['pr_ref_no'] for r in po_rows],
        'วันที่อนุมัติใบขอซื้อ': [
            normalize_datetime(
                pr_approval_map.get(po_items_grouped.get(r['id'], empty_items)['requisition_id'])
            )
            for r in po_rows
        ],
        'รหัสสินค้า': [', '.join(map(str, po_items_grouped.get(r['id'], empty_items)['product_ids'])) for r in po_rows],
        'รายการสินค้า': [', '.join(map(str, po_items_grouped.get(r['id'], empty_items)['product_names'])) for r in po_rows],
        'ใช้ในระบบงาน': [', '.join(map(str, po_items_grouped.get(r['id'], empty_items)['machines'])) for r in po_rows], #ใช้ในระบบงาน version ใหม่ดึงจาก car.name + car.code อันเก่าดึงจาก machine 10/10/2024
        'วันที่ต้องการ': [', '.join(map(str, po_items_grouped.get(r['id'], empty_items)['desired_dates'])) for r in po_rows],
        'ระดับความเร่งด่วน': [', '.join(map(str, po_items_grouped.get(r['id'], empty_items)['urgencies'])) for r in po_rows],
        'ระยะเวลาในการซื้อ': [
            cal_days_between_nagative(
                r['receive_update'],
                po_items_grouped.get(r['id'], empty_items)['first_desired_date'],
            )
            for r in po_rows
        ],
        'ความล่าช้าในการรับของ': [
            cal_days_between_nagative(r['receive_update'], r['due_receive_update'])
            for r in po_rows
        ],
    }

    df1 = pd.DataFrame(data1)

    totals = queryset.aggregate(
        c_id=Count('id'),
        s_t_f_d=Sum('total_after_discount'),
        s_vat=Sum('vat'),
        s_amount=Sum('amount'),
    )
    data2 = {'เลขที่': 'รวมทั้งสิ้น',
            'วันที่': [totals['c_id']],
            'บริษัท': 'ใบ',
            'รหัสผู้จำหน่าย': '',
            'ผู้จำหน่าย': '',
            'วันที่กำหนดรับของ': '',
            'รับของวันที่': '',
            'เครดิต': '',
            'V': '',
            'ส่วนลดท้ายบิล': '',
            'มูลค่าสินค้า': [totals['s_t_f_d']],
            'VAT.': [totals['s_vat']],
            'รวมทั้งสิ้น': [totals['s_amount']],
            }

    df2 = pd.DataFrame(data2, index=[0])

    data3 = {"เลขที่": ['ระดับความเร่งด่วน', '', '', ''], "วันที่": ['1 = A', '2 = B', '3 = C', '4 = D'], "บริษัท": ['ภายใน 48 ชม.', '3-5 วัน', '7 วัน', '15 วัน']}
    df3 = pd.DataFrame(data3, index=[0, 1, 2, 3])

    data4 = {"เลขที่": ['ระยะเวลาในการซื้อ คือ วันที่ต้องการเทียบกับรับของวันที่', '', ''], "วันที่": ['น้อยกว่า 0', 'เท่ากับ 0', 'มากกว่า 0'], "บริษัท": ['รับของช้ากว่าวันที่ต้องการ', 'รับของตรงกับวันที่ต้องการ', 'รับของเร็วกว่าวันที่ต้องการ']}
    df4 = pd.DataFrame(data4, index=[0, 1, 2])

    data5 = {"เลขที่": ['ความล่าช้าในการรับของ คือ วันที่กำหนดรับของเทียบกับรับของวันที่', '', ''], "วันที่": ['น้อยกว่า 0', 'เท่ากับ 0', 'มากกว่า 0'], "บริษัท": ['รับของช้ากว่าวันที่กำหนดรับของ', 'รับของตรงกับวันที่กำหนดรับของ', 'รับของเร็วกว่าวันที่ต้องการ']}
    df5 = pd.DataFrame(data5, index=[0, 1, 2])

    frames = [df1, df2, df3, df4, df5]
    result = pd.concat(frames)

    output = BytesIO()
    output.seek(0)
    
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=PO_Report_({active}).xlsx'

    with pd.ExcelWriter(response, engine='xlsxwriter', engine_kwargs={'options': {'strings_to_numbers': True}}) as writer:
        result.to_excel(writer, index=False)
        #ขยายคอลัมน์วันที่ ไม่งั้น Excel แสดงเป็น ##### เพราะวันที่กว้างกว่าความกว้าง default ของคอลัมน์
        worksheet = writer.sheets['Sheet1']
        worksheet.set_column('B:B', 12)  #วันที่
        worksheet.set_column('G:H', 12)  #วันที่กำหนดรับของ, รับของวันที่
        worksheet.set_column('T:T', 12)  #วันที่อนุมัติใบขอซื้อ

    return response

def exportExcelSummaryByProductValue(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    output = BytesIO()
    output.seek(0)
    
    response = HttpResponse(
        output.getvalue(),
        content_type='application/ms-excel'
    )
    response['Content-Disposition'] = f'attachment; filename=Report_Product_By_Value({active}).xls'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('รายงานสรุปตามมูลค่าสินค้า', cell_overwrite_ok=True) # this will make a sheet named Users Data

    # Sheet header, first row
    row_num = 0

    font_style = xlwt.XFStyle()
    font_style.font.bold = True

    columns = ['รหัสสินค้า', 'รายละเอียด', 'หน่วยนับ', 'ราคาต่อหน่วย','ราคาเฉลี่ยต่อหน่วย', 'จำนวนครั่งที่สั่งซื้อ', 'ปริมาณซื้อสุทธิ', 'รวมมูลค่าซื้อ', 'ความเร่งด่วนเฉลี่ย', 'ใช้ในระบบงาน']

    for col_num in range(len(columns)):
        ws.write(row_num, col_num, columns[col_num], font_style) # at 0 row 0 column 

    # Sheet body, remaining rows
    font_style = xlwt.XFStyle()
    decimal_style = xlwt.easyxf(num_format_str='#,##0.00')

    my_q = Q(po__approver_status = 2, po__is_cancel = False)

    #ถ้ามีสิทธิดูรายงานทั้งหมด ในแท็ป ALL จะดึงรายงานของทุกๆบริษัทมา
    if  is_view_report_all(request.user) and active == 'ALL':
        pass
    else:
        my_q &=Q(po__branch_company__code__in = company_in)

    #กรองด้วย filter ชุดเดียวกับหน้ารายงาน เพื่อให้ Excel ตรงกับผลที่กรองบนหน้าเว็บทุก field
    po_item_qs = PurchaseOrderItemFilter(request.GET, queryset = PurchaseOrderItem.objects.filter(my_q)).qs

    rows = po_item_qs.values_list('item__product_id', 'item__product__name', 'item__product__unit__name','item__product_id').annotate(avg = Avg('unit_price'), count = Count('item__product_id'), quantity = Sum('quantity'), total_price = Sum('price'), ugency = Round(Avg('item__urgency'))).order_by('-total_price')

    po_items = po_item_qs.annotate(
                car_name_code=Concat('item__requisit__car__name', 'item__requisit__car__code'),
                mc=Case(
                    When(~Q(car_name_code =''), then='car_name_code'),
                    default='item__machine'
                )).values('item__product_id','unit_price','mc') #ใช้ในระบบงาน version ใหม่ดึงจาก car.name + car.code อันเก่าดึงจาก machine 10/10/2024

    total_price = po_item_qs.aggregate(Sum('price'))
    sum_total_price = total_price['price__sum']
    
    for row in rows:
        row_num += 1
        for col_num in range(len(row)):
            if col_num > 3:
                ws.write(row_num, col_num, row[col_num], decimal_style)
            else:
                ws.write(row_num, col_num, row[col_num], font_style)


        strUnitPrice = ""
        strMachine = ""

        # loop po item
        for item in po_items:
            if row[0] == item['item__product_id']:
                strUnitPrice = " ".join([strUnitPrice, str(item['unit_price']), ", "])
                strMachine = " ".join([strMachine, str(item['mc']), ", "])
        #remove , in last item
        strUnitPrice = strUnitPrice[:-2]
        strMachine = strMachine[:-2]
        ws.write(row_num, 3, strUnitPrice, decimal_style)
        ws.write(row_num, 9, strMachine, font_style)

    ws.write(row_num+1, 0, "รวมทั้งสิ้น", font_style)
    ws.write(row_num+1, 7, sum_total_price, decimal_style)

    ws.write(row_num+3, 0, "ระดับความเร่งด่วน", font_style)
    ws.write(row_num+3, 1, "1.00 = A", font_style)
    ws.write(row_num+3, 2, "ภายใน 48 ชม.", font_style)

    ws.write(row_num+4, 1, "2.00 = B", font_style)
    ws.write(row_num+4, 2, "3-5 วัน", font_style)

    ws.write(row_num+5, 1, "3.00 = C", font_style)
    ws.write(row_num+5, 2, "7 วัน", font_style)

    ws.write(row_num+6, 1, "4.00 = D", font_style)
    ws.write(row_num+6, 2, "15 วัน", font_style)

    wb.save(response)

    return response

def exportExcelSummaryByProductFrequently(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    output = BytesIO()
    output.seek(0)
    
    response = HttpResponse(
        output.getvalue(),
        content_type='application/ms-excel'
    )
    response['Content-Disposition'] = f'attachment; filename=Report_Product_By_Frequently({active}).xls'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('รายงานสรุปตามจำนวนครั้งที่ซื้อ', cell_overwrite_ok=True) # this will make a sheet named Users Data

    # Sheet header, first row
    row_num = 0

    font_style = xlwt.XFStyle()
    font_style.font.bold = True

    columns = ['รหัสสินค้า', 'รายละเอียด', 'หน่วยนับ', 'ราคาต่อหน่วย','ราคาเฉลี่ยต่อหน่วย', 'จำนวนครั่งที่สั่งซื้อ', 'ปริมาณซื้อสุทธิ', 'รวมมูลค่าซื้อ', 'ความเร่งด่วนเฉลี่ย', 'ใช้ในระบบงาน']

    for col_num in range(len(columns)):
        ws.write(row_num, col_num, columns[col_num], font_style) # at 0 row 0 column 

    # Sheet body, remaining rows
    font_style = xlwt.XFStyle()
    decimal_style = xlwt.easyxf(num_format_str='#,##0.00')

    my_q = Q(po__approver_status = 2, po__is_cancel = False)

    #ถ้ามีสิทธิดูรายงานทั้งหมด ในแท็ป ALL จะดึงรายงานของทุกๆบริษัทมา
    if  is_view_report_all(request.user) and active == 'ALL':
        pass
    else:
        my_q &=Q(po__branch_company__code__in = company_in)

    #กรองด้วย filter ชุดเดียวกับหน้ารายงาน เพื่อให้ Excel ตรงกับผลที่กรองบนหน้าเว็บทุก field
    po_item_qs = PurchaseOrderItemFilter(request.GET, queryset = PurchaseOrderItem.objects.filter(my_q)).qs

    rows = po_item_qs.values_list('item__product_id', 'item__product__name', 'item__product__unit__name','item__product_id').annotate(avg = Avg('unit_price'), count = Count('item__product_id'), quantity = Sum('quantity'), total_price = Sum('price'), ugency = Round(Avg('item__urgency'))).order_by('-count')

    po_items = po_item_qs.annotate(
                car_name_code=Concat('item__requisit__car__name', 'item__requisit__car__code'),
                mc=Case(
                    When(~Q(car_name_code =''), then='car_name_code'),
                    default='item__machine'
                )).values('item__product_id','unit_price','mc') #ใช้ในระบบงาน version ใหม่ดึงจาก car.name + car.code อันเก่าดึงจาก machine 10/10/2024

    total_price = po_item_qs.aggregate(Sum('price'))
    sum_total_price = total_price['price__sum']
    
    for row in rows:
        row_num += 1
        for col_num in range(len(row)):
            if col_num > 3:
                ws.write(row_num, col_num, row[col_num], decimal_style)
            else:
                ws.write(row_num, col_num, row[col_num], font_style)

        strUnitPrice = ""
        strMachine = ""

        # loop po item
        for item in po_items:
            if row[0] == item['item__product_id']:
                strUnitPrice = " ".join([strUnitPrice, str(item['unit_price']), ", "])
                strMachine = " ".join([strMachine, str(item['mc']), ", "])
        #remove , in last item
        strUnitPrice = strUnitPrice[:-2]
        strMachine = strMachine[:-2]
        
        ws.write(row_num, 3, strUnitPrice, decimal_style)
        ws.write(row_num, 9, strMachine, font_style)

    ws.write(row_num+1, 0, "รวมทั้งสิ้น", font_style)
    ws.write(row_num+1, 7, sum_total_price, decimal_style)

    ws.write(row_num+3, 0, "ระดับความเร่งด่วน", font_style)
    ws.write(row_num+3, 1, "1.00 = A", font_style)
    ws.write(row_num+3, 2, "ภายใน 48 ชม.", font_style)

    ws.write(row_num+4, 1, "2.00 = B", font_style)
    ws.write(row_num+4, 2, "3-5 วัน", font_style)

    ws.write(row_num+5, 1, "3.00 = C", font_style)
    ws.write(row_num+5, 2, "7 วัน", font_style)

    ws.write(row_num+6, 1, "4.00 = D", font_style)
    ws.write(row_num+6, 2, "15 วัน", font_style)

    wb.save(response)

    return response

#ค้นหารายการสินค้าที่สั่งซื้อ 5 รายการล่าสุด
def searchLastPoItem(request):
    strName = "<table class='table table-striped'><thead class = 'thead-dark'><tr><th>เลขที่</th><th>วันที่</th><th>ราคาต่อหน่วย</th><th>หน่วย</th><th>เกรด/ยี่ห้อ</th><th>จากร้าน</th><th>ซื้อโดย</th><th>เจ้าหน้าที่จัดซื้อ</th></thead></tr>"
    item = request.GET.getlist('itemList[]', None)
    
    product = RequisitionItem.objects.filter(id__in = item).values('product__id')
    count = 0

    for pd in product:
        try:
            po_item = PurchaseOrderItem.objects.filter(item__product__id = pd['product__id'], unit_price__isnull = False , po__approver_status = 2).order_by('-po__created')[:5]

            strName = ''.join([strName, "<tr class='bg-info text-white'><td colspan='8'><b>" + po_item[0].item.product.id + " : "+ po_item[0].item.product.name +"</b></td></tr>"])
            index = 1
            if po_item:
                for i in po_item:

                    if i.po.cp:
                        cp_item = ComparisonPriceItem.objects.filter(item = i.item, cp = i.po.cp.id , bidder__is_select = True)
                        brand = cp_item[0].brand
                    else:
                        brand = ''   

                    ''' กดเข้าไปดูแต่ละ po ได้
                    show_po_url = reverse('showPO', args=[i.po.id, 4])

                    href_string = f'<a href="{show_po_url}">{i.po.created.strftime("%d/%m/%Y")}</a>'

                    strName = ''.join([strName, "<tr>"])
                    strName = ''.join([
                        strName,
                        "<td>" + str(index) + ")</td>",
                        "<td>" + href_string + "</td>",
                        "<td>" + str(i.item.product_name) + "</td>",
                        "<td>" + f'{i.unit_price:,}' + "</td>",
                        "<td>" + str(i.unit.name) + "</td>",
                        "<td>" + str(brand) + "</td>",
                        "<td>" + str(i.po.distributor.name) + "</td>",
                        "<td>" + str(i.po.branch_company.name) + "</b></td>",
                        "<td>" + str(i.po.stockman_user) + "</b></td>"
                    ])
                    '''

                    strName = ''.join([strName, "<tr>"])
                    strName = ''.join([strName, "<td>" + str(index) + ")</td><td><b>"+ i.po.created.strftime("%d/%m/%Y") + "</td><td>"+ f'{i.unit_price:,}' + "</td><td>" + str(i.unit.name) + "</td><td>" + str(brand) + "</td><td>" + str(i.po.distributor.name) + "</td><td>" + str(i.po.branch_company.name) + "</b></td>"+ "</td><td>" + str(i.po.stockman_user) + "</b></td>"])
                    strName = ''.join([strName, "</tr>"])
                    index += 1
            count += 1
        except IndexError or PurchaseOrderItem.DoesNotExist:
            strName = ''.join([strName, "<tr><td class='alert alert-warning' colspan='8'><b>ไม่มีรายการ "+pd['product__id']+" ที่ซื้อล่าสุด</b></td></tr>"])

    strName = ''.join([strName, "</table>"])

    data = {
        'instance': strName,
    }
    return JsonResponse(data)

def get_grade(average_total_rate):
    if 90 <= average_total_rate <= 100:
        return 'A'
    elif 80 <= average_total_rate < 90:
        return 'B'
    elif 70 <= average_total_rate < 80:
        return 'C'
    elif 60 <= average_total_rate < 70:
        return 'D'
    elif 60 < average_total_rate :
        return 'F'
    else:
        return '-'

def exportToExcelRateDistributor(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    company_name = BranchCompanyBaseAdress.objects.filter(branch_company__code = active).values_list('address__name_th', flat=True)[:1] or None

    output = BytesIO()
    output.seek(0)
    
    response = HttpResponse(
        output.getvalue(),
        content_type='application/ms-excel'
    )
    response['Content-Disposition'] = f'attachment; filename=rate_distributor_report_({active}).xlsx'

    wb = Workbook()
    ws = wb.active

    distributor_id_from = request.GET.get('distributor_id_from') or None
    distributor_id_to = request.GET.get('distributor_id_to') or None
    distributor = request.GET.get('distributor') or None

    my_q = Q()
    if distributor_id_from is not None:
        my_q &= Q(distributor__id__gte = distributor_id_from)
    if distributor_id_to is not None:
        my_q &= Q(distributor__id__lte = distributor_id_to)
    if distributor is not None :
        my_q &=Q(distributor__name__icontains = distributor)

    rd = RateDistributor.objects.filter(my_q, po__branch_company__code__in = company_in, grade__isnull = False).values('distributor__id')
    distributors = Distributor.objects.filter(id__in = rd)

    title = [company_name[0] if company_name else 'บริษัททั้งหมด', '', '', 'บัญชีรายชื่อผู้ขายที่ผ่านการอนุมัติแล้ว Approved Provider List : APL']
    ws.append(title)
    ws.row_dimensions[1].height = 40
    
    header = ['ลำดับ', 'รหัส Provide','รายชื่อผู้ขาย/ผู้รับจ้าง (Provide)', 'ที่อยู่','เบอร์โทร']
    six_month_periods = get_six_month_periods()

    for period_start, period_end in six_month_periods:
        header.append(f'ครั้งที่ { "1" if period_start.strftime("%m") == "01" else "2" } ปี {period_start.strftime("%Y")}')
    
    ws.append(header)
    ws.row_dimensions[2].height = 40

    column_num = len(six_month_periods)

    for index, distributor_data in enumerate(distributors):
        distributor_id = distributor_data.id
        distributor = Distributor.objects.get(pk=distributor_id)
        row = [index+1]
        row.append(distributor.id)
        row.append(distributor.name)
        row.append(distributor.address)
        row.append(distributor.tel)

        for period_start, period_end in six_month_periods:
            avg_total_rate = RateDistributor.objects.filter(
                distributor=distributor,
                organizer_update__range=[period_start, period_end],
                po__branch_company__code__in = company_in,
            ).aggregate(Avg('total_rate'))['total_rate__avg'] or 0
            grade = get_grade(avg_total_rate)
            row.append(grade)

        ws.append(row)
        ws.row_dimensions[index+3].height = 30

    try:
        # Set the column widths
        for column_cells in ws.columns:
            max_length = 0
            column = column_cells[2].column_letter
            for cell in column_cells:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = (max_length + 2) 
            ws.column_dimensions[column].width = adjusted_width
    
        # Center-align cell content and get cell index
        for row_index, row in enumerate(ws.iter_rows(), 1):
            for cell_index, cell in enumerate(row, 1):
                if row_index == 1:
                    cell.alignment = Alignment(horizontal='center')

                if cell_index > 5:
                    cell.alignment = Alignment(horizontal='center')

        side = Side(border_style='thin', color='000000')
        set_border(ws, side)

        ws.merge_cells(start_row=1, start_column = 1, end_row=1, end_column=3)
        ws.merge_cells(start_row=1, start_column = 4, end_row=1, end_column= column_num + 5)
    except:
        pass 

    wb.save(response)
    return response

def get_six_month_periods():
    start_date = date(2023, 1, 1)
    end_date = datetime.date.today()

    periods = []
    while start_date < end_date:
        period_end = getLastDayInSixMonth(start_date)
        periods.append((start_date, period_end))
        start_date = period_end + timedelta(days=1)

    return periods

def getLastDayInSixMonth(start_date):
    try:
        period_end = start_date.replace(month=start_date.month + 6) - timedelta(days=1)
    except ValueError:
        period_end = datetime.date(start_date.year, 12, 31)
    
    return  period_end

def setSessionCompany(request):
    name = request.GET.get('title', None)
    request.session['company_code'] = name
    company = BaseBranchCompany.objects.get(code = request.session.get('company_code', 'ALL'))
    request.session['company'] = company.affiliated.name_sh
    data = {
        'instance': request.session.get('company_code', 'ALL'),
    }
    return JsonResponse(data)

def viewInvoice(request):
    active = request.session.get('company_code', 'ALL')
    data = Invoice.objects.filter(branch_company__code = active, is_express = False)

    #กรองข้อมูล
    myFilter = InvoidFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    
    context = {
        'ivs': dataPage,
        'isDelIv' : is_del_iv(request.user),
        'isSupplies' : is_supplies(request.user),
        'filter':myFilter,
        'iv_page': "tab-active",
        'iv_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "invoice/viewInvoice.html", context)

def showInvoice(request, iv_id, mode):
    active = request.session.get('company_code', 'ALL')

    items = InvoiceItem.objects.filter(iv = iv_id)
    iv = Invoice.objects.get(id = iv_id)

    page = IVPageMode(mode)
    show = IVShowMode(mode)

    context = {
        'items': items,
        'iv': iv,
        page:"tab-active",
        show:"show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }

    return render(request, "invoice/showInvoice.html", context)

def removeInvoice(request, iv_id):
    iv = Invoice.objects.get(id = iv_id)

    #set invoice_id เป็น None ด้วย
    rq = Requisition.objects.get(invoice_id = iv_id)
    rq.invoice_id = None
    rq.iv_ref_no = None
    rq.is_edit = True
    rq.save()

    #ลบ item ใน PurchaseOrder ด้วย
    items = InvoiceItem.objects.filter(iv = iv)
    items.delete()
    #ลบ PurchaseOrder ทีหลัง
    iv.delete()
    return redirect('viewInvoice')

def exportExcelRQ(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    ref_no = request.GET.get('ref_no') or None
    name = request.GET.get('name') or None
    section = request.GET.get('section') or None
    organizer = request.GET.get('organizer') or None
    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    my_q = Q()
    if ref_no is not None:
        my_q &= Q(requisit__ref_no__icontains = ref_no)
    if name is not None:
        my_q &= Q(requisit__name__first_name__icontains = name)
    if section is not None:
        my_q &= Q(requisit__section = section)
    if organizer is not None :
        my_q &=Q(requisit__organizer = organizer)
    if start_created is not None:
        my_q &= Q(requisit__created__gte = start_created)
    if end_created is not None:
        my_q &=Q(requisit__created__lte = end_created)

    my_q &=Q(requisit__purchase_requisition_id__isnull = False)

    #ถ้ามีสิทธิดูรายงานของบริษัททั้งหมด ในแท็ป ALL จะดึงรายงานของทุกๆบริษัทมา
    if  is_view_report_all(request.user) and active == 'ALL':
        pass
    else:
        my_q &=Q( requisit__branch_company__code__in = company_in )

    queryset = RequisitionItem.objects.filter(my_q).order_by('requisit__id')
    if not queryset.exists():
        return HttpResponse("No data to export.")

    data1 = {
            'วันที่': queryset.values_list('requisit__created', flat=True),
            'บริษัท': queryset.values_list('requisit__branch_company__name', flat=True),            
            'ทะเบียนรถ/เครื่องจักร/หน่วยงาน': queryset.annotate(
                                            car_name_code=Concat('requisit__car__name', 'requisit__car__code'),
                                            mc =Case(
                                                When(~Q(car_name_code =''), then='car_name_code'),
                                                default='machine'
                                            )).values_list('mc', flat=True), #ใช้ในระบบงาน version ใหม่ดึงจาก car.name + car.code อันเก่าดึงจาก machine 10/10/2024
            'ประเภทการซ่อม': queryset.values_list('requisit__repair_type__name', flat=True),
            'เลขที่ใบขอเบิก': queryset.values_list('requisit__ref_no', flat=True),
            'รหัสสินค้า': queryset.values_list('product__id', flat=True),
            'สินค้า': queryset.values_list('product_name', flat=True),
            'จำนวน': queryset.values_list('quantity', flat=True),
            'หน่วย': queryset.values_list('unit', flat=True),
            'หน่วยงาน': queryset.values_list('requisit__agency__name', flat=True),
            'แผนกคชจ.': queryset.values_list('requisit__expense_dept__name', flat=True)
            }

    df1 = pd.DataFrame(data1)

    data2 = {
            'วันที่': 'รวมใบขอเบิก',
            'บริษัท': [queryset.values('requisit__id').distinct().count()],
            'ทะเบียนรถ/เครื่องจักร/หน่วยงาน': 'ใบ',
            'ประเภทการซ่อม': '',
            'เลขที่ใบขอเบิก': '',
            'รหัสสินค้า': '',
            'สินค้า': '',
            'จำนวน': '',
            'หน่วย': '',
            'หน่วยงาน': '',
            'แผนกคชจ.': '',
            }

    df2 = pd.DataFrame(data2, index=[0])

    frames = [df1, df2]
    result = pd.concat(frames)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Requisition_Report_({active}).xlsx'

    with pd.ExcelWriter(response, engine='xlsxwriter', engine_kwargs={'options': {'strings_to_numbers': True}}) as writer:
        result.to_excel(writer, index=False)

    return response

def exportExcelIVToExpress(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    ref_no = request.GET.get('ref_no') or None
    bring_name = request.GET.get('bring_name') or None
    payer_name = request.GET.get('payer_name') or None
    expense_dept = request.GET.get('expense_dept') or None
    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    my_q = Q()
    if ref_no is not None:
        my_q &= Q(iv__ref_no__icontains = ref_no)
    if bring_name is not None:
        my_q &= Q(iv__bring_name__startswith = bring_name)
    if start_created is not None:
        my_q &= Q(iv__created__gte = start_created)
    if end_created is not None:
        my_q &=Q(iv__created__lte = end_created)
    if payer_name is not None:
        my_q &= Q(iv__payer_name = payer_name)
    if expense_dept is not None :
        my_q &=Q(iv__expense_dept = expense_dept)

    #ถ้ามีสิทธิดูรายงานของบริษัททั้งหมด ในแท็ป ALL จะดึงรายงานของทุกๆบริษัทมา
    if  is_view_report_all(request.user) and active == 'ALL':
        pass
    else:
        my_q &=Q(iv__branch_company__code__in = company_in)

    queryset = InvoiceItem.objects.filter(my_q).order_by('iv__id')
    if not queryset.exists():
        return HttpResponse("No data to export.")

    data1 = {'เลขที่ใบจ่ายสินค้าภายใน': queryset.values_list('iv__ref_no', flat=True),
            'วันที่': queryset.values_list('iv__created', flat=True),
            'รหัสบริษัท': queryset.values_list('iv__branch_company__code', flat=True),
            'บริษัท': queryset.values_list('iv__branch_company__name', flat=True),
            'แผนกคชจ.': queryset.values_list('iv__expense_dept__name', flat=True),
            'รหัสสินค้า' : queryset.values_list('item__product__id', flat=True),
            'รายการสินค้า' : queryset.values_list('item__product__name', flat=True),
            'จำนวน' : queryset.values_list('quantity', flat=True),
            'หน่วย' : queryset.values_list('unit', flat=True),
            'ผู้เบิก' : queryset.values_list(
                        Concat(F('iv__bring_name__first_name'),  Value(" "), F('iv__bring_name__last_name')), 
                        flat=True
                    ),
            'ผู้จ่าย' : queryset.values_list(
                        Concat(F('iv__payer_name__first_name'),  Value(" "), F('iv__payer_name__last_name')),
                        flat=True
                    ),
            'หน่วย' : queryset.values_list('unit', flat=True),
            'หมายเหตุ' :queryset.values_list(
                            Concat(F('iv__car__name'), F('iv__car__code')), 
                            flat=True
                        ),
            'หมายเหตุเพิ่มเติม' : queryset.values_list('iv__note', flat=True),
            }

    df1 = pd.DataFrame(data1)
    frames = [df1]
    result = pd.concat(frames)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=IB_to_Express_Report_({active}).xlsx'

    with pd.ExcelWriter(response, engine='xlsxwriter', engine_kwargs={'options': {'strings_to_numbers': True}}) as writer:
        result.to_excel(writer, index=False)

    return response

#################################
############# API ###############
#################################

############# Login API ###############
class LoginApiView(APIView):
    permission_classes = []

    def post(self, request: Request):
        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(username=username, password=password)
        if user is not None:
            tokens = create_jwt_pair_for_user(user)

            response = {"message": "Login Successfull", "tokens": tokens}
            return Response(data=response, status=status.HTTP_200_OK)

        else:
            return Response(data={"message": "Invalid email or password"})

    def get(self, request: Request):
        content = {"user": str(request.user), "auth": str(request.auth)}

        return Response(data=content, status=status.HTTP_200_OK)

############# SignUp API ###############   
class SignUpApiView(generics.GenericAPIView):
    serializer_class = SignUpSerializer
    permission_classes = []

    def post(self, request: Request):
        data = request.data

        serializer = self.serializer_class(data=data)

        if serializer.is_valid():
            serializer.save()

            response = {"message": "User Created Successfully", "data": serializer.data}

            return Response(data=response, status=status.HTTP_201_CREATED)

        return Response(data=serializer.errors, status=status.HTTP_400_BAD_REQUEST)

############# PO API ###############
class SmallResultsSetPagination(PageNumberPagination):
    page_size = 100  # or any number suitable for your frontend

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiOverviewPO(request):
    api_urls = {
        'Api Overview Po': '/po/api/',
        'Detail PO View':'/po/api/detail/<str:ref_no>/',
        'Detail PO Item View':'/po/items/api/detail/<str:ref_no>/',
        'Detail PO Item by Product Id View':'/po/product/api/detail/<str:ref_no>/<str:prod_id>',
        'All PO View Between Date':'/po/api/all/between/<str:start_date>/<str:end_date>/',
        'All PO Item View Between Date':'/po/items/api/all/between/<str:start_date>/<str:end_date>/',
    }
    return Response(api_urls)

############# PO  Items API ###############
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detailPO(request, ref_no):
    queryset = PurchaseOrder.objects.get(ref_no = ref_no)
    serializer = PurchaseOrderSerializer(queryset, many = False)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detailPOItems(request, ref_no):
    queryset = PurchaseOrderItem.objects.filter(po__ref_no = ref_no)
    serializer = PurchaseOrderItemSerializer(queryset, many = True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detailPOProductItems(request, ref_no, prod_id):
    queryset = PurchaseOrderItem.objects.filter(po__ref_no = ref_no, item__product_id = prod_id)
    serializer = PurchaseOrderItemSerializer(queryset, many = True)
    items_as_dict = {str(i): item for i, item in enumerate(serializer.data)}
    return Response({"items": items_as_dict})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def allPO(request, start_date, end_date):
    queryset = PurchaseOrder.objects.filter(
       created__range=[start_date, end_date]
    ).select_related(
        'address_company',
        'po_type',
        'distributor',
        'vat_type',
        'credit',
        'delivery',
    ).prefetch_related(
        'purchaseorderitem_set__item__requisit__car'
    )
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = PurchaseOrderSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def allPOItems(request, start_date, end_date):
    queryset = PurchaseOrderItem.objects.filter(
       po__created__range=[start_date, end_date]
    ).select_related(
        'po',
        'item__product',
        'unit',
    )
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = PurchaseOrderItemSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiOverviewCar(request):
    api_urls = {
        'Api Overview Car':'/car/api/',
        'All Car View':'/car/api/all/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def allCar(request):
    queryset = BaseCar.objects.all()
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = BaseCarSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiOverviewDriverAndCar(request):
    api_urls = {
        'Api Overview Driver and Car':'/driver/car/api/',
        'All Car View':'/driver/car/api/all/',
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def allDriverAndCar(request):
    queryset = UserCarDepartment.objects.filter(
       car__isnull = False
    )
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = UserCarDepartmentSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

####### Api แจ้งซ่อม ########
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def allBaseCarDepartment(request):
    queryset = BaseCarDepartment.objects.filter(~Q(id = 4)) #ปิดรถร้อยเกาะก่อน
    serializer = BaseCarDepartmentSerializer(queryset, many = True)
    return Response(serializer.data)

def exportExcelByExpense(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    stockman_user = request.GET.get('stockman_user') or None
    ref_no = request.GET.get('ref_no') or None
    distributor = request.GET.get('distributor') or None
    amount_min = request.GET.get('amount_min') or None
    amount_max = request.GET.get('amount_max') or None
    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    start_date, end_date = get_month_start_end()
    if not start_created:
        start_created = start_date
    if not end_date:
        end_created = end_date

    my_q = Q()
    if stockman_user is not None:
        my_q = Q(po__stockman_user = stockman_user)
    if ref_no is not None:
        my_q &= Q(po__ref_no__icontains = ref_no)
    if distributor is not None:
        my_q &= Q(po__distributor__name__startswith = distributor)
    if start_created is not None:
        my_q &= Q(po__created__gte = start_created)
    if end_created is not None:
        my_q &=Q(po__created__lte = end_created)
    if amount_min is not None:
        my_q &= Q(po__amount__gte = amount_min)
    if amount_max is not None :
        my_q &=Q(po__amount__lte = amount_max)

    my_q &=Q(po__approver_status = 2, po__is_cancel = False)
    my_q &=Q(item__requisit__agency__name__isnull = False, item__requisit__expense_dept__name__isnull = False)
    
    #ถ้ามีสิทธิดูรายงานของบริษัททั้งหมด ในแท็ป ALL จะดึงรายงานของทุกๆบริษัทมา
    if  is_view_report_all(request.user) and active == 'ALL':
        pass
    else:
        my_q &=Q(po__branch_company__code__in = company_in)

    # Your existing queryset
    queryset = PurchaseOrderItem.objects.filter(my_q).values(
        'item__requisit__agency__name',
        'item__requisit__expense_dept__name'
    ).annotate(
        sum_amount=Sum('price'),
        oil_lir=Sum(Case(When(item__product__category__slug='OL', then='quantity'), output_field=models.DecimalField())),
        oil_amount=Sum(Case(When(item__product__category__slug='OL', then='price'), output_field=models.DecimalField())),
        sum_other=Sum(Case(When(~Q(item__product__category__slug='OL'), then='price'), output_field=models.DecimalField()))
    ).order_by(
        'item__requisit__agency__name', 'item__requisit__expense_dept__name'
    )

    if not queryset.exists():
        return HttpResponse("No data to export.")

    # Prepare data
    internal_data = []
    external_data = []

    for item in queryset:
        row = {
            'แผนก': item['item__requisit__expense_dept__name'],
            'ลิตร': item['oil_lir'] or '',
            'บาท': item['oil_amount'] or '',
            'น้ำมันม.หล่อลื่น+': item['sum_other'] or '',
            'รวม': item['sum_amount'] or 0
        }
        
        if "ภายนอก" in item['item__requisit__agency__name']:
            external_data.append(row)
        else:
            internal_data.append(row)

    internal_data = prepare_data(internal_data) or []
    external_data = prepare_data(external_data) or []

    # สร้าง Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "รายงานค่าใช้จ่ายพัสดุ"

    # สไตล์
    header_font = Font(bold=True, size=12)
    section_font = Font(bold=True)
    center_alignment = Alignment(horizontal='center', vertical='center')
    border = Border(
        left=Side(style='thin'), 
        right=Side(style='thin'),
        top=Side(style='thin'), 
        bottom=Side(style='thin')
    )

    start_created = safe_str_to_date(start_created) or start_date
    end_created = safe_str_to_date(end_created)  or end_date

    # ส่วนหัวหลัก
    ws.merge_cells('A1:E1')
    ws['A1'] = "PO รายงานค่าใช้จ่ายพัสดุ " + start_created.strftime('%d/%m/%Y') + " ถึง " + end_created.strftime('%d/%m/%Y')
    ws['A1'].font = header_font
    ws['A1'].alignment = center_alignment

    # หัวคอลัมน์
    ws.append(['แผนกคชจ.', 'น้ำมันโซล่า', '', 'น้ำมันม.หล่อลื่น+', 'รวมจำนวนเงิน'])
    ws.append(['', 'ลิตร', 'บาท', 'ค่าอะไหล่/สิ่งของ', 'บาท'])

    # Merge และจัดรูปแบบเซลล์ A2 และ A3
    ws.merge_cells('A2:A3')
    ws['A2'].alignment = Alignment(horizontal='center', vertical='center')
    ws['A2'].font = Font(bold=True)
    ws['A2'] = "แผนก"  # ข้อความที่คุณต้องการแสดง
        
    # รวมหัวคอลัมน์และจัดสไตล์
    ws.merge_cells('B2:C2')
    for row in ws.iter_rows(min_row=2, max_row=3):
        for cell in row:
            cell.font = Font(bold=True)
            cell.alignment = center_alignment
            cell.border = border

    current_row = 4
    if internal_data:
        # ข้อมูลหน่วยงานภายใน
        ws.merge_cells(f'A{current_row}:E{current_row}')
        ws[f'A{current_row}'] = "หน่วยงานภายใน"
        ws[f'A{current_row}'].font = section_font
        ws[f'A{current_row}'].alignment = center_alignment
        current_row += 1

        for item in internal_data:
            ws.append([
                item['แผนก'],
                item['ลิตร'],
                item['บาท'],
                item['น้ำมันม.หล่อลื่น+'],
                item['รวม']
            ])
            current_row += 1

        # ผลรวมหน่วยงานภายใน
        ws.append([
            "รวมหน่วยงานภายใน",
            safe_sum(internal_data, 'ลิตร'),
            safe_sum(internal_data, 'บาท'),
            safe_sum(internal_data, 'น้ำมันม.หล่อลื่น+'),
            safe_sum(internal_data, 'รวม')
        ])
        for col in range(1, 6):
            cell = ws.cell(row=current_row, column=col)
            cell.font = Font(bold=True)
            if col in [2, 3, 4, 5]:  # Numeric columns
                cell.number_format = '#,##0.00'
        current_row += 1

    if external_data:
        # ข้อมูลหน่วยงานภายนอก
        ws.merge_cells(f'A{current_row}:E{current_row}')
        ws[f'A{current_row}'] = "หน่วยงานภายนอก"
        ws[f'A{current_row}'].font = section_font
        ws[f'A{current_row}'].alignment = center_alignment
        current_row += 1

        for item in external_data:
            ws.append([
                item['แผนก'],
                item['ลิตร'],
                item['บาท'],
                item['น้ำมันม.หล่อลื่น+'],
                item['รวม']
            ])
            current_row += 1
            
        # ผลรวมหน่วยงานภายนอก
        ws.append([
            "รวมหน่วยงานภายนอก",
            safe_sum(external_data, 'ลิตร'),
            safe_sum(external_data, 'บาท'),
            safe_sum(external_data, 'น้ำมันม.หล่อลื่น+'),
            safe_sum(external_data, 'รวม')
        ])
        for col in range(1, 6):
            cell = ws.cell(row=current_row, column=col)
            cell.font = Font(bold=True)
            if col in [2, 3, 4, 5]:  # Numeric columns
                cell.number_format = '#,##0.00'
        current_row += 1

    # Add one empty row as separator
    ws.append([''] * 5)  # Empty row separator

    # Add GRAND TOTAL row (sum of both internal and external)
    grand_total_row = current_row + 1

    # Calculate grand totals
    grand_total_liter = safe_sum(internal_data, 'ลิตร') + safe_sum(external_data, 'ลิตร')
    grand_total_baht = safe_sum(internal_data, 'บาท') + safe_sum(external_data, 'บาท')
    grand_total_other = safe_sum(internal_data, 'น้ำมันม.หล่อลื่น+') + safe_sum(external_data, 'น้ำมันม.หล่อลื่น+')
    grand_total_amount = safe_sum(internal_data, 'รวม') + safe_sum(external_data, 'รวม')

    # Create grand total row (showing all sums)
    ws[f'A{grand_total_row}'] = "รวมทั้งหมด"
    ws[f'B{grand_total_row}'] = grand_total_liter
    ws[f'C{grand_total_row}'] = grand_total_baht
    ws[f'D{grand_total_row}'] = grand_total_other
    ws[f'E{grand_total_row}'] = grand_total_amount

    # Apply formatting to grand total row
    for col in range(1, 6):
        cell = ws.cell(row=grand_total_row, column=col)
        cell.font = Font(bold=True)
        if col in [2, 3, 4, 5]:  # Numeric columns
            cell.number_format = '#,##0.00'
        if col == 1:  # Label column
            cell.alignment = Alignment(horizontal='center', vertical='center')

    # Apply special border style
    for col in range(1, 6):
        ws.cell(row=grand_total_row, column=col).border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='double')  # Double line for emphasis
        )

    # ใส่กรอบให้ทุกเซลล์
    for row in ws.iter_rows(min_row=1, max_row=current_row, max_col=5):
        for cell in row:
            cell.border = border

    # Adjust column widths if needed
    column_widths = {'A': 40, 'B': 15, 'C': 15, 'D': 20, 'E': 15}
    for col, width in column_widths.items():
        ws.column_dimensions[col].width = width

    # สร้าง HttpResponse
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Expense by Department({active}).xlsx'
    
    wb.save(response)
    return response

# แก้ไขการคำนวณผลรวมให้รองรับค่าว่าง
def safe_sum(items, key):
    return sum(float(item[key]) for item in items if item[key] and str(item[key]).replace('.','',1).isdigit())

# แปลงข้อมูลให้ปลอดภัย
def prepare_data(data):
    for item in data:
        for key in item:
            if item[key] is None:
                item[key] = ''
            elif isinstance(item[key], (int, float)):
                continue
            elif str(item[key]).replace('.','',1).isdigit():
                item[key] = float(item[key])
    return data
    
def get_month_start_end(date=None):
    if date is None:
        date = datetime.date.today()
    
    start_date = date.replace(day=1)  # First day of the month
    next_month = date.month % 12 + 1
    next_month_year = date.year + (1 if next_month == 1 else 0)
    end_date = datetime.date(next_month_year, next_month, 1) - datetime.timedelta(days=1)  # Last day of the month
    
    return start_date, end_date

def safe_str_to_date(date_str):
    if date_str and isinstance(date_str, str):  # Check if it's a valid string
        try:
            return datetime.datetime.strptime(date_str, '%Y-%m-%d')  # Convert only if valid
        except ValueError:
            pass  # In case of an invalid format, ignore and return None
    return None  # Return None if input is invalid or empty

# Flow เก่า 29/04/2568
def viewExInvoice_old(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    '''
    data = ExOESTNH.objects.using('pg_db').filter(comcod = 'SLC').order_by('-docdat', '-docnum')

    #กรองข้อมูล
    myFilter = ExOESTNHFilter(request.GET, queryset = data)
    data = myFilter.qs

    '''
    data = Invoice.objects.filter(is_express = True, branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = InvoidFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    
    context = {
        'ivs': dataPage,
        'filter':myFilter,
        'ex_old_iv_page': "tab-active",
        'ex_old_iv_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "express/viewExInvoice_old.html", context)

#เฉพาะศิลาชัยก่อน 28/04/2025
def updateInvoiceFromExpress(request):
    if request.method == "GET":
        active = request.session.get('company_code')
        company_in = findCompanyIn(request)
        b_com = BaseBranchCompany.objects.filter(code = active)

        update_invoice(b_com)

        return JsonResponse({"success": True, "message": "Invoices updated successfully"})

    return JsonResponse({"success": False, "message": "Invalid request"}, status=400)

#เฉพาะศิลาชัยก่อน 28/04/2025
def update_invoice(all_company):
    for b_com in all_company:
        find_iv_id = list(
            InvoiceItem.objects.filter(
                is_express=False,
                iv__ref_no__startswith = b_com.invoice_code,
                iv__branch_company__affiliated__name = b_com.affiliated.name
            )
            .values_list('iv__ref_no', flat=True)
            .order_by('iv__ref_no').distinct()
        )
            
        iv_ex = ExOESTND.objects.using('pg_db').filter(
            docnum__in = find_iv_id , comcod = b_com.affiliated.name
        ).order_by('docnum', 'seqnum').values('seqnum', 'docnum', 'stkcod', 'ordqty', 'unitpr', 'trnval')

        for ex in iv_ex:
            invoice_item = InvoiceItem.objects.filter(
                iv__ref_no=ex['docnum'], 
                item__product__id=ex['stkcod'], 
                iv__branch_company__affiliated__name = b_com.affiliated.name,
            ).first()

            if invoice_item:
                invoice_item.is_express = True
                invoice_item.quantity = ex['ordqty']
                invoice_item.unit_price = ex['unitpr']
                invoice_item.price = ex['trnval']
                invoice_item.save()

        try:
            af_iv = InvoiceItem.objects.filter(
                is_express = True,
                iv__branch_company__affiliated__name = b_com.affiliated.name,
                iv__ref_no__startswith = b_com.invoice_code,
            ).values_list('iv', flat=True).distinct()

            iv = Invoice.objects.filter(id__in=af_iv, is_express=False)
            for i in iv:
                i.total_price = InvoiceItem.objects.filter(iv=i.id).aggregate(total_sum=Sum('price'))['total_sum']
                i.is_express = True
                i.save()
        except Invoice.DoesNotExist:
            pass

#เฉพาะศิลาชัยก่อน 28/04/2025
def send_4am_summary():
    try:
        #all_company = BaseBranchCompany.objects.filter(~Q(code = 'ALL'))
        all_company = BaseBranchCompany.objects.filter(code = 'SLC')
        update_invoice(all_company)
    except :
        pass

''' ปิด BackgroundScheduler 08-05-2025
# Schedule the tasks
#เฉพาะศิลาชัยก่อน 28/04/2025
scheduler = BackgroundScheduler()
scheduler.add_job(
    send_4am_summary,
    trigger=CronTrigger(hour=4, minute=0),
    id="4am_summary",
    replace_existing=True,
)
scheduler.start()
'''

def exportExcelByIVExpense(request):
    STKTYP_CATEGORIES = (
        'อะไหล่', 'พัสดุ',
        'เบนซิล', 'วัตถุระเบิด', 'ทรัพย์สิน', 'เครื่องมือช่าง', 'สิ้นเปลือง',
    )
    FIRST_CAT_COL = 6
    TOTAL_COL = FIRST_CAT_COL + len(STKTYP_CATEGORIES)
    NUM_COLS = TOTAL_COL
    HEADER_END_ROW = 3
    DATA_START_ROW = 4
    NUMERIC_COLS = range(2, NUM_COLS + 1)
    first_cat_letter = get_column_letter(FIRST_CAT_COL)
    last_cat_letter = get_column_letter(FIRST_CAT_COL + len(STKTYP_CATEGORIES) - 1)
    total_letter = get_column_letter(TOTAL_COL)

    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    # ดึงสาขาทั้งหมดที่ user มีสิทธิ์
    b_coms = BaseBranchCompany.objects.filter(code__in=company_in)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    start_date, end_date = get_month_start_end()
    if not start_created:
        start_created = start_date
    if not end_created:
        end_created = end_date

    iv_filters = Q()
    soc_filters = Q()
    comcod_list = []
    for b_com in b_coms:
        if b_com.affiliated:
            comcod_list.append(b_com.affiliated.name)
            if b_com.invoice_code:
                iv_filters |= Q(comcod=b_com.affiliated.name, docnum__startswith=b_com.invoice_code)
            if b_com.oi_invoice_code:
                iv_filters |= Q(comcod=b_com.affiliated.name, docnum__startswith=b_com.oi_invoice_code)
            if b_com.soc_code:
                soc_filters |= Q(comcod=b_com.affiliated.name, docnum__startswith=b_com.soc_code)
            if b_com.oi_soc_code:
                soc_filters |= Q(comcod=b_com.affiliated.name, docnum__startswith=b_com.oi_soc_code)

    comcod_list = list(set(comcod_list))  # unique

    expense_annotations = {
        'sum_amount': Sum('trnval'),
        'oil_lir': Sum(Case(
            When(stktyp='น้ำมันดีเซล', then='ordqty'),
            output_field=models.DecimalField(),
        )),
        'eg_o_amount': Sum(Case(
            When(stktyp='น้ำมันหล่อลื่น', then='trnval'),
            output_field=models.DecimalField(),
        )),
        'eg_o_oil_lir': Sum(Case(
            When(stktyp='น้ำมันหล่อลื่น', then='ordqty'),
            output_field=models.DecimalField(),
        )),
        'oil_amount': Sum(Case(
            When(stktyp='น้ำมันดีเซล', then='trnval'),
            output_field=models.DecimalField(),
        )),
    }
    for cat in STKTYP_CATEGORIES:
        expense_annotations[cat] = Sum(Case(
            When(stktyp=cat, then='trnval'),
            output_field=models.DecimalField(),
        ))

    # หน่วยงานภายใน - ใช้ Subquery แทน extra() และไม่ materialize docnum list
    if iv_filters:
        nh_in_docs = ExOESTNH.objects.using('pg_db').filter(
            iv_filters,
            docdat__range=(start_created, end_created),
        )
    else:
        nh_in_docs = ExOESTNH.objects.using('pg_db').none()

    depcod_subquery = nh_in_docs.filter(
        docnum=OuterRef('docnum'),
        comcod=OuterRef('comcod'),
    ).values('depcod')[:1]

    in_rows = list(
        ExOESTND.objects.using('pg_db')
        .filter(
            comcod__in=comcod_list,
            docnum__in=nh_in_docs.values('docnum'),
        )
        .annotate(depcod=Subquery(depcod_subquery))
        .values('depcod')
        .annotate(**expense_annotations)
        .order_by('depcod')
    )

    # หน่วยงานภายนอก
    if soc_filters:
        nh_ex_docs = ExOEINVH.objects.using('pg_db').filter(
            soc_filters,
            docdate__range=(start_created, end_created),
        )
    else:
        nh_ex_docs = ExOEINVH.objects.using('pg_db').none()

    cusnam_subquery = nh_ex_docs.filter(
        docnum=OuterRef('docnum'),
        comcod=OuterRef('comcod'),
    ).values('cusnam')[:1]

    ex_rows = list(
        ExOEINVD.objects.using('pg_db')
        .filter(
            comcod__in=comcod_list,
            docnum__in=nh_ex_docs.values('docnum'),
        )
        .annotate(cusnam=Subquery(cusnam_subquery))
        .values('cusnam')
        .annotate(**expense_annotations)
        .order_by('cusnam')
    )

    if not in_rows and not ex_rows:
        return HttpResponse("No data to export.")

    def build_expense_row(label, item):
        row = {
            'แผนก': label,
            'ลิตร': item['oil_lir'] or '-',
            'บาท': item['oil_amount'] or '-',
            'ลิตร.': item['eg_o_oil_lir'] or '-',
            'บาท.': item['eg_o_amount'] or '-',
            'รวม': item['sum_amount'] or 0,
        }
        for cat in STKTYP_CATEGORIES:
            row[cat] = item.get(cat) or '-'
        return row

    def row_values(item):
        return [
            item['แผนก'],
            item['ลิตร'],
            item['บาท'],
            item['ลิตร.'],
            item['บาท.'],
        ] + [item[cat] for cat in STKTYP_CATEGORIES] + [item['รวม']]

    def total_values(label, data):
        return [
            label,
            safe_sum(data, 'ลิตร'),
            safe_sum(data, 'บาท'),
            safe_sum(data, 'ลิตร.'),
            safe_sum(data, 'บาท.'),
        ] + [safe_sum(data, cat) for cat in STKTYP_CATEGORIES] + [safe_sum(data, 'รวม')]

    dept_ids = [
        item['depcod'].strip()
        for item in in_rows
        if item.get('depcod') is not None
    ]
    dept_map = {
        str(d['id']): d['name']
        for d in BaseExpenseDepartment.objects.filter(id__in=dept_ids).values('id', 'name')
    }

    internal_data = []
    for item in in_rows:
        depcod = (item.get('depcod') or '').strip() or '-'
        dep_name = dept_map.get(depcod, depcod)
        internal_data.append(build_expense_row(dep_name, item))

    external_data = [
        build_expense_row(item.get('cusnam') or '-', item)
        for item in ex_rows
    ]

    internal_data = prepare_data(internal_data) or []
    external_data = prepare_data(external_data) or []

    wb = Workbook()
    ws = wb.active
    ws.title = "รายงานค่าใช้จ่ายพัสดุ"

    header_font = Font(bold=True, size=12)
    section_font = Font(bold=True)
    center_alignment = Alignment(horizontal='center', vertical='center')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin'),
    )

    start_created = safe_str_to_date(start_created) or start_date
    end_created = safe_str_to_date(end_created) or end_date

    ws.merge_cells(f'A1:{get_column_letter(NUM_COLS)}1')
    ws['A1'] = (
        "รายงานค่าใช้จ่ายพัสดุ "
        + start_created.strftime('%d/%m/%Y')
        + " ถึง "
        + end_created.strftime('%d/%m/%Y')
    )
    ws['A1'].font = header_font
    ws['A1'].alignment = center_alignment

    ws['A2'] = 'แผนกคชจ.'
    ws['B2'] = 'น้ำมันโซล่า'
    ws.merge_cells('B2:C2')
    ws['D2'] = 'น้ำมันหล่อลื่น'
    ws.merge_cells('D2:E2')
    ws['F2'] = 'ค่าอะไหล่/สิ่งของ+'
    ws.merge_cells(f'{first_cat_letter}2:{last_cat_letter}2')
    ws[f'{total_letter}2'] = 'รวมจำนวนเงิน'

    ws['B3'] = 'ลิตร'
    ws['C3'] = 'บาท'
    ws['D3'] = 'ลิตร.'
    ws['E3'] = 'บาท.'
    ws[f'{total_letter}3'] = 'บาท'

    for idx, cat in enumerate(STKTYP_CATEGORIES):
        ws.cell(row=3, column=FIRST_CAT_COL + idx, value=cat)

    ws.merge_cells('A2:A3')
    ws['A2'] = 'แผนก'
    ws.merge_cells(f'{total_letter}2:{total_letter}3')

    for row in ws.iter_rows(min_row=2, max_row=HEADER_END_ROW, max_col=NUM_COLS):
        for cell in row:
            cell.font = Font(bold=True)
            cell.alignment = center_alignment
            cell.border = border

    def format_data_row(row_num):
        for col in NUMERIC_COLS:
            ws.cell(row=row_num, column=col).number_format = '#,##0.00'

    current_row = DATA_START_ROW
    if internal_data:
        ws.merge_cells(f'A{current_row}:E{current_row}')
        ws[f'A{current_row}'] = "หน่วยงานภายใน"
        ws[f'A{current_row}'].font = section_font
        ws[f'A{current_row}'].alignment = center_alignment
        current_row += 1

        for item in internal_data:
            ws.append(row_values(item))
            format_data_row(current_row)
            current_row += 1

        ws.append(total_values("รวมหน่วยงานภายใน", internal_data))
        for col in range(1, NUM_COLS + 1):
            cell = ws.cell(row=current_row, column=col)
            cell.font = Font(bold=True)
            if col in NUMERIC_COLS:
                cell.number_format = '#,##0.00'
        current_row += 1

    if external_data:
        ws.merge_cells(f'A{current_row}:E{current_row}')
        ws[f'A{current_row}'] = "หน่วยงานภายนอก"
        ws[f'A{current_row}'].font = section_font
        ws[f'A{current_row}'].alignment = center_alignment
        current_row += 1

        for item in external_data:
            ws.append(row_values(item))
            format_data_row(current_row)
            current_row += 1

        ws.append(total_values("รวมหน่วยงานภายนอก", external_data))
        for col in range(1, NUM_COLS + 1):
            cell = ws.cell(row=current_row, column=col)
            cell.font = Font(bold=True)
            if col in NUMERIC_COLS:
                cell.number_format = '#,##0.00'
        current_row += 1

    ws.append([''] * NUM_COLS)
    grand_total_row = current_row + 1

    grand_values = total_values("รวมทั้งหมด", internal_data + external_data)
    for col_idx, value in enumerate(grand_values, start=1):
        cell = ws.cell(row=grand_total_row, column=col_idx, value=value)
        cell.font = Font(bold=True)
        if col_idx in NUMERIC_COLS:
            cell.number_format = '#,##0.00'
        if col_idx == 1:
            cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='double'),
        )

    for row in ws.iter_rows(min_row=1, max_row=current_row, max_col=NUM_COLS):
        for cell in row:
            cell.border = border

    ws.column_dimensions['A'].width = 40
    for col_idx in range(2, NUM_COLS + 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = 15

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename=Expense by Department({active}).xlsx'
    wb.save(response)
    return response

def exportToExcelAllExpensesRegistration(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    # ดึงสาขาทั้งหมดที่ user มีสิทธิ์
    b_coms = BaseBranchCompany.objects.filter(code__in=company_in)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    start_date, end_date = get_month_start_end()
    if not start_created:
        start_created = start_date
    if not end_date:
        end_created = end_date

    if isinstance(start_created, str):
        start_created = datetime.datetime.strptime(start_created, '%Y-%m-%d').date()
    if isinstance(end_created, str):
        end_created = datetime.datetime.strptime(end_created, '%Y-%m-%d').date()

    # สร้าง filter จากทุกสาขาที่ user มีสิทธิ์
    iv_q = Q()
    comcod_list = []
    for b_com in b_coms:
        if b_com.affiliated:
            comcod_list.append(b_com.affiliated.name)
            if b_com.invoice_code:
                iv_q |= Q(comcod=b_com.affiliated.name, docnum__startswith=b_com.invoice_code)
            if b_com.oi_invoice_code:
                iv_q |= Q(comcod=b_com.affiliated.name, docnum__startswith=b_com.oi_invoice_code)
    comcod_list = list(set(comcod_list))

    if not iv_q:
        return HttpResponse("No data to export.")

    # 1. ดึงเลขที่เอกสารที่ถูกต้องจากฐานข้อมูลหลักตามช่วงเวลา
    valid_docs = ExOESTNH.objects.using('pg_db').filter(
        iv_q,
        docdat__range=(start_created, end_created)
    ).values_list('docnum', flat=True)

    if not valid_docs.exists():
        return HttpResponse("No data to export.")

    # Subquery สำหรับดึงวันที่เอกสารจากตาราง NH
    docdat_subquery = ExOESTNH.objects.using('pg_db').filter(
        docnum=OuterRef('docnum'),
        comcod=OuterRef('comcod')
    ).values('docdat')[:1]

    # 2. ดึงข้อมูลจากตาราง ND และทำการ Group By รถ/เครื่องจักร แยกตามเดือนปี
    iv = ExOESTND.objects.using('pg_db').filter(
        docnum__in=valid_docs,
        comcod__in=comcod_list
    ).annotate(
        docdat=Subquery(docdat_subquery)
    ).annotate(
        year=ExtractYear('docdat'),
        month=ExtractMonth('docdat')
    ).values(
        'stkdes',
        'year',
        'month'
    ).annotate(
        oil_lir=Sum(Case(When(stktyp='น้ำมันดีเซล', then='ordqty'), output_field=models.DecimalField())),
        oil_amount=Sum(Case(When(stktyp='น้ำมันดีเซล', then='trnval'), output_field=models.DecimalField())),
        eg_o_oil_lir=Sum(Case(When(stktyp='น้ำมันหล่อลื่น', then='ordqty'), output_field=models.DecimalField())),
        eg_o_amount=Sum(Case(When(stktyp='น้ำมันหล่อลื่น', then='trnval'), output_field=models.DecimalField())),
        sum_other=Sum(Case(When(Q(stktyp='อะไหล่') | Q(stktyp='พัสดุ'), then='trnval'), output_field=models.DecimalField()))
    ).order_by('stkdes', 'year', 'month')

    # เตรียมช่วงเดือนภาษาไทย
    month_year_range = [
        (dt.month, dt.year)
        for dt in rrule(MONTHLY, dtstart=start_created, until=end_created)
    ]

    thai_months = {
        1: "ม.ค.", 2: "ก.พ.", 3: "มี.ค.", 4: "เม.ย.",
        5: "พ.ค.", 6: "มิ.ย.", 7: "ก.ค.", 8: "ส.ค.",
        9: "ก.ย.", 10: "ต.ค.", 11: "พ.ย.", 12: "ธ.ค."
    }

    # 3. เริ่มสร้างไฟล์ Excel
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    
    cols_per_month = 5
    month_count = len(month_year_range)

    # จัดทำโครงสร้างหัวตาราง (Headers 3 แถว)
    headers1 = ['ลำดับ', 'รหัส', 'ทะเบียนรถ/เครื่องจักร']
    headers2 = ['ลำดับ', 'รหัส', 'ทะเบียนรถ/เครื่องจักร']
    headers3 = ['ลำดับ', 'รหัส', 'ทะเบียนรถ/เครื่องจักร']

    for m, y in month_year_range:
        headers1 += [f"{thai_months[m]} {y}"] * cols_per_month
        headers2 += ['น้ำมันดีเซล', 'น้ำมันดีเซล', 'น้ำมันหล่อลื่น', 'น้ำมันหล่อลื่น', 'ค่าอะไหล่+']
        headers3 += ['ลิตร', 'บาท', 'ลิตร', 'บาท', 'บาท']

    # แทรกหัวข้อกลุ่มคอลัมน์สรุปรวมประเภท ท้ายสุดต่อจากข้อมูลเดือนทั้งหมด
    headers1 += ['รวมทั้งหมด', 'รวมทั้งหมด', 'รวมทั้งหมด', 'รวมเงิน']
    headers2 += ['รวมน้ำมันดีเซล', 'รวมน้ำมันหล่อลื่น', 'รวมค่าอะไหล่+', 'รวมเงิน']
    headers3 += ['บาท', 'บาท', 'บาท', 'บาท']

    sheet.append(headers1)
    sheet.append(headers2)
    sheet.append(headers3)

    # สั่งมัดรวมเซลล์ (Merge Cells) สำหรับหัวตารางคงที่
    sheet.merge_cells('A1:A3')
    sheet.merge_cells('B1:B3')
    sheet.merge_cells('C1:C3')

    # มัดรวมเซลล์สำหรับฝั่งรายเดือน
    count = 3
    for i in range(month_count):
        sheet.merge_cells(start_row=1, start_column=1+count, end_row=1, end_column=5+count)
        sheet.merge_cells(start_row=2, start_column=1+count, end_row=2, end_column=2+count)
        sheet.merge_cells(start_row=2, start_column=3+count, end_row=2, end_column=4+count)
        count += cols_per_month

    # มัดรวมเซลล์สำหรับกลุ่มสรุปตอนท้ายตามโครงสร้างรูปภาพ
    total_start_col = 4 + (month_count * cols_per_month) 
    sheet.merge_cells(start_row=1, start_column=total_start_col, end_row=1, end_column=total_start_col+2) 
    sheet.merge_cells(start_row=1, start_column=total_start_col+3, end_row=2, end_column=total_start_col+3) 

    # จัดกลุ่มข้อมูลรถลงใน Data Map
    data_map = {}
    for row in iv:
        key = row['stkdes']
        month_key = (row['month'], row['year'])
        if key not in data_map:
            data_map[key] = {}
        data_map[key][month_key] = row

    # เตรียมตัวแปร Array สำหรับรวมผลแนวตั้ง
    total_cols_count = 3 + (month_count * cols_per_month) + 4 
    col_totals = [Decimal('0') for _ in range(total_cols_count + 1)] 

    # 4. วนลูปบันทึกข้อมูลรถแต่ละคัน (Row-by-Row)
    for index, (car, months) in enumerate(data_map.items(), start=1):
        try:
            car_name, car_code = car.split(":")
        except:
            car_code = ''
            car_name = car
    
        row_data = [index, car_code, car_name]
        
        # ตัวแปรสะสมผลรวมแนวนอนรายประเภท (ดึงเฉพาะจำนวนเงินที่เป็น "บาท")
        total_diesel_car = Decimal('0')
        total_lube_car = Decimal('0')
        total_spare_car = Decimal('0')

        for m, y in month_year_range:
            r = months.get((m, y), {})
            
            oil_lir = Decimal(str(r.get('oil_lir') or 0))
            oil_amt = Decimal(str(r.get('oil_amount') or 0))
            lube_lir = Decimal(str(r.get('eg_o_oil_lir') or 0))
            lube_amt = Decimal(str(r.get('eg_o_amount') or 0))
            spare_amt = Decimal(str(r.get('sum_other') or 0))

            row_data.extend([oil_lir, oil_amt, lube_lir, lube_amt, spare_amt])
            
            # สะสมแยกประเภทหน่วยบาท
            total_diesel_car += oil_amt
            total_lube_car += lube_amt
            total_spare_car += spare_amt

        # รวมยอดสุทธิท้ายแถวของรถคันนี้
        total_money_car = total_diesel_car + total_lube_car + total_spare_car

        # ต่อท้ายข้อมูลแถวด้วยคอลัมน์สรุปรวมทั้งหมด
        row_data.extend([total_diesel_car, total_lube_car, total_spare_car, total_money_car])
        sheet.append(row_data)

        # บันทึกสะสมยอดรวมสำหรับนำไปเขียนแถวสรุปด้านล่างสุด (แนวตั้ง)
        for c_idx, val in enumerate(row_data[3:], start=4):
            if val:
                col_totals[c_idx] += Decimal(str(val))

    # 5. สร้างแถว "รวมทั้งสิ้น" (Grand Total Row) ไว้ท้ายตาราง
    grand_total_row = ['รวมทั้งสิ้น', '', '']
    for c_idx in range(4, total_cols_count + 1):
        grand_total_row.append(col_totals[c_idx])
    
    sheet.append(grand_total_row)
    last_row_idx = sheet.max_row

    # 6. ตกแต่งสไตล์ จัดรูปเล่มความกว้าง และฟอร์แมตเซลล์ทั้งหมด (High Performance)
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
    bold_font = Font(bold=True)
    center_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

    for col_idx in range(1, total_cols_count + 1):
        col_letter = get_column_letter(col_idx)
        
        # ปรับขนาดความกว้างตามความเหมาะสมของข้อมูล
        if col_letter == 'C':
            sheet.column_dimensions[col_letter].width = 25
        else:
            sheet.column_dimensions[col_letter].width = 15

        for row_idx in range(1, last_row_idx + 1):
            cell = sheet.cell(row=row_idx, column=col_idx)
            cell.border = thin_border

            # หากเป็นส่วนของหัวตาราง (แถว 1-3) บังคับเป็น "ตัวหนา" และ "จัดกึ่งกลาง"
            if row_idx <= 3:
                cell.font = bold_font
                cell.alignment = center_alignment
                continue

            # ล้างค่า 0 ให้แสดงผลเป็นค่าว่างเพื่อความสะอาดตา
            if cell.value == 0:
                cell.value = None

            # จัดรูปแบบตัวเลขและการแสดงผลคอมมาทศนิยมสองตำแหน่ง
            if col_idx != 1 and isinstance(cell.value, (int, float, Decimal)):
                cell.number_format = '#,##0.00'

            # เพิ่มเติม: ดักตรวจถ้าเป็นคอลัมน์รวมสรุปด้านท้าย ให้แสดงตัวหนา (Bold) ทั้งแนวดิ่ง
            if col_idx >= total_start_col:
                cell.font = bold_font

    # ปรับแต่งแถว "รวมทั้งสิ้น" บรรทัดสุดท้ายให้เป็นตัวหนาทั้งหมดทุกคอลัมน์
    for col_idx in range(1, total_cols_count + 1):
        sheet.cell(row=last_row_idx, column=col_idx).font = bold_font

    # ตรึงแนวสายตาที่คอลัมน์ D แถวที่ 4
    sheet.freeze_panes = "D4"

    # 7. ส่งออกผลลัพธ์ผ่าน HTTP Response บันทึกเป็นไฟล์ Excel (.xlsx)
    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=expenses_registration_({active}).xlsx'
    return response


def exportToExcelRegistrationAndRepair(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    # ดึงสาขาทั้งหมดที่ user มีสิทธิ์
    b_coms = BaseBranchCompany.objects.filter(code__in=company_in)

    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    start_date, end_date = get_month_start_end()
    if not start_created:
        start_created = start_date
    if not end_date:
        end_created = end_date

    my_q = Q()
    if start_created is not None:
        my_q &= Q(docdat__gte = start_created)
    if end_created is not None:
        my_q &=Q(docdat__lte = end_created)

    # สร้าง filter จากทุกสาขาที่ user มีสิทธิ์
    iv_q = Q()
    comcod_list = []
    for b_com in b_coms:
        if b_com.affiliated and b_com.invoice_code:
            iv_q |= Q(comcod=b_com.affiliated.name, docnum__startswith=b_com.invoice_code)
            comcod_list.append(b_com.affiliated.name)
    comcod_list = list(set(comcod_list))

    if not iv_q:
        return HttpResponse("No data to export.")

    my_q &= iv_q

    if isinstance(start_created, str):
        date_start = datetime.datetime.strptime(start_created, '%Y-%m-%d').date()

    if isinstance(end_created, str):
        date_end = datetime.datetime.strptime(end_created, '%Y-%m-%d').date()

    # Generate (month, year) pairs within the selected range
    month_year_range = [
        (dt.month, dt.year) for dt in rrule(MONTHLY, dtstart=date_start, until=date_end)
    ]

    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    thai_months = {
        '1': 'ม.ค.', '2': 'ก.พ.', '3': 'มี.ค.', '4': 'เม.ย.', '5': 'พ.ค.', '6': 'มิ.ย.',
        '7': 'ก.ค.', '8': 'ส.ค.', '9': 'ก.ย.', '10': 'ต.ค.', '11': 'พ.ย.', '12': 'ธ.ค.'
    }

    base_car = ExOESTNH.objects.using('pg_db').filter(
       my_q, 
       remark__isnull = False,
    ).values(
        'remark'
    ).distinct().order_by('remark')

    docdat_subquery = ExOESTNH.objects.using('pg_db').filter(
        remark__isnull = False
    ).filter(
        my_q
    ).filter(
        docnum=OuterRef('docnum'),
        comcod=OuterRef('comcod'),
    ).values('docdat')[:1]

    note2_subquery = ExOESTNH.objects.using('pg_db').filter(
        remark__isnull = False
    ).filter(
        my_q
    ).filter(
        docnum=OuterRef('docnum'),
        comcod=OuterRef('comcod'),
    ).values('note2')[:1]

    if not base_car.exists():
        return HttpResponse("No data to export.")

    workbook = openpyxl.Workbook()
    if base_car:
        for car in base_car:
            queryset = ExOESTND.objects.using('pg_db').filter(
                iv_q,
                stkdes=car['remark']
            ).annotate(
                docdat=Subquery(docdat_subquery)
            ).values(
                'docdat'
            ).annotate(
                note2=Subquery(note2_subquery)
            ).values(
                'note2'
            ).annotate(
                year=ExtractYear('docdat'),
                month=ExtractMonth('docdat'),
            ).annotate(
                month_year=Concat(
                    Cast('month', models.CharField()),
                    Value('-'),
                    Cast('year', models.CharField()),
                    output_field=models.CharField()
                )
            ).values(
                'note2',
                'month_year', 'year', 'month'
            ).annotate(
                sum_amount=Sum(Case(
                    When(~Q(stkcod__startswith='OL'), then='trnval'),
                    output_field=models.DecimalField()
                ))
            ).order_by('year', 'month')

            try:
                car_name, car_code = car['remark'].split(":")
            except:
                car_code = ''
                car_name = car['remark']
            
            sheet_name = sanitize_sheet_title(car_name + " " + car_code)
            sheet = workbook.create_sheet(title=sheet_name)

            headers1 = [ car_name + " " + car_code ] + [f"{thai_months[str(m)]} {y}" for m, y in month_year_range]
            sheet.append(headers1)

            headers2 = [''] + ['ค่าอะไหล่ + ค่าแรง + น้ำมันหล่อลื่น'] * len(month_year_range)
            sheet.append(headers2)

            sheet.merge_cells(f'A1:A2')

            header_row = next(sheet.iter_rows(min_row=1, max_row=1))
            header_map = {cell.value: idx for idx, cell in enumerate(header_row)}

            # Group data by repair type
            grouped_data = defaultdict(dict)
            for item in queryset:
                if item['year'] and item['month'] and item['note2']:
                    month = str(int(item['month']))  # convert to int, then back to str
                    year = str(item['year'])

                    #ดึงประเภทการซ่อมจากในระบบ
                    try:
                        rt = BaseRepairType.objects.get(id = item['note2'].strip())
                        repair_type = rt.name
                    except BaseRepairType.DoesNotExist:
                        repair_type = str(item['note2'])

                    month_th = f"{thai_months[month]} {year}"
                    amount = float(item['sum_amount'] or 0)
                    grouped_data[repair_type][month_th] = amount

            for repair_type, month_data in grouped_data.items():
                row_data = [''] * len(header_row)
                row_data[0] = repair_type
                for month, amount in month_data.items():
                    col_idx = header_map.get(month)
                    if col_idx is not None:
                        row_data[col_idx] = float(amount)
                sheet.append(row_data)

            column_index = len(month_year_range) + 2
            row_index = sheet.max_row + 1

            #คำนวนรวมทั้งสิ้น
            sheet.cell(row=row_index, column=1, value='รวมทั้งสิ้น')
            sum_by_col = Decimal('0.00')
            for col in range(2, column_index):
                for row in range(3, row_index):
                    sum_by_col = sum_by_col + Decimal( sheet.cell(row=row, column=col).value or '0.00' )
                sheet.cell(row=row_index, column=col, value=sum_by_col).number_format = '#,##0.00'
                sheet.cell(row=row_index, column=col).font = Font(bold=True)
                sum_by_col = Decimal('0.00')

            # Set column widths , number format and กรอบ
            for column_cells in sheet.columns:
                max_length = 0
                column = column_cells[2].column_letter
                for cell in column_cells:
                    cell.border = thin_border
                    try:
                        if isinstance(cell.value, float):
                            cell.number_format = '#,##0.00'
                        if len(str(cell.value)) > max_length:
                            max_length = len(cell.value)
                    except:
                        pass
                adjusted_width = max_length + 2
                sheet.column_dimensions[column].width = adjusted_width
                sheet.column_dimensions[column].height = 20

        workbook.remove(workbook['Sheet'])
    else:
        worksheet = workbook.active
        worksheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลรายงานสรุปตามทะเบียนรถและประเภทการซ่อม')

    output = BytesIO()
    output.seek(0)
    
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=Type of Repair({active}).xlsx'

    workbook.save(response)
    return response



def getExQueryset(request, model, code_field, date_field):
    # ดึงเอกสาร express ของสาขาที่ user มีสิทธิ์ และมีรหัสเอกสาร (code_field) ของสาขานั้น
    company_in = findCompanyIn(request)
    b_coms = BaseBranchCompany.objects.filter(code__in=company_in).exclude(**{f'{code_field}__isnull': True}).exclude(**{code_field: ''})
    query = Q()
    for b in b_coms:
        if b.affiliated:
            query |= Q(comcod=b.affiliated.name, docnum__startswith=getattr(b, code_field))
    if query:
        return model.objects.using('pg_db').filter(query).order_by(f'-{date_field}', '-docnum', 'comcod')
    return model.objects.using('pg_db').none()

def viewExInvoice(request):
    active = request.session.get('company_code', 'ALL')
    data = getExQueryset(request, ExOESTNH, 'invoice_code', 'docdat')

    #กรองข้อมูล
    myFilter = ExOESTNHFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    
    context = {
        'ois': dataPage,
        'filter':myFilter,
        'ex_iv_page': "tab-active",
        'ex_iv_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "express/viewExInvoice.html", context)

def viewExOiInvoice(request):
    active = request.session.get('company_code', 'ALL')
    data = getExQueryset(request, ExOESTNH, 'oi_invoice_code', 'docdat')

    #กรองข้อมูล
    myFilter = ExOESTNHFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    
    context = {
        'ois': dataPage,
        'filter':myFilter,
        'ex_o_i_page': "tab-active",
        'ex_o_i_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "express/viewExOiInvoice.html", context)

def viewExSOC(request):
    active = request.session.get('company_code', 'ALL')
    data = getExQueryset(request, ExOEINVH, 'soc_code', 'docdate')

    #กรองข้อมูล
    myFilter = ExOEINVHFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    
    context = {
        'ies': dataPage,
        'filter':myFilter,
        'ex_ie_page': "tab-active",
        'ex_ie_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "express/viewExSOC.html", context)

def viewExOiSOC(request):
    active = request.session.get('company_code', 'ALL')
    data = getExQueryset(request, ExOEINVH, 'oi_soc_code', 'docdate')

    #กรองข้อมูล
    myFilter = ExOEINVHFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)
    
    context = {
        'ies': dataPage,
        'filter':myFilter,
        'ex_o_ie_page': "tab-active",
        'ex_o_ie_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "express/viewExOiSOC.html", context)

def chunked(items, size=1000):
    items = list(items)
    for i in range(0, len(items), size):
        yield items[i:i + size]

def getExOESTNHRows(queryset, with_repair):
    # สร้างแถวของตารางใบจ่ายภายใน (ดึงรายละเอียดทีละก้อน แทน get_items/get_total_price ทีละแถว)
    headers = list(queryset.values('docnum', 'comcod', 'docdat', 'depcod', 'remark', 'note2', 'note3'))
    comcods = {h['comcod'] for h in headers}

    stkcods = defaultdict(list)
    totals = defaultdict(Decimal)
    for chunk in chunked({h['docnum'] for h in headers}):
        details = ExOESTND.objects.using('pg_db').filter(docnum__in=chunk, comcod__in=comcods).order_by('docnum', 'seqnum').values('docnum', 'comcod', 'stkcod', 'trnval')
        for d in details:
            key = (d['docnum'], d['comcod'])
            stkcod = (d['stkcod'] or '').strip()  # ข้อมูล express เป็น CHAR มีช่องว่างต่อท้าย
            if stkcod not in stkcods[key]:
                stkcods[key].append(stkcod)
            totals[key] += d['trnval'] or 0

    products = {}
    for chunk in chunked({c for codes in stkcods.values() for c in codes}):
        products.update(Product.objects.filter(id__in=chunk).values_list('id', 'name'))
    departments = dict(BaseExpenseDepartment.objects.values_list('id', 'name'))
    repair_types = dict(BaseRepairType.objects.values_list('id', 'name'))

    rows = []
    for h in headers:
        key = (h['docnum'], h['comcod'])
        items = "\n".join(f"{c} : {products[c]}" for c in stkcods[key] if c in products)
        depcod = (h['depcod'] or '').strip()
        depnam = f"{depcod} {departments[depcod]}" if depcod in departments else ''
        row = [h['docnum'], h['docdat'], items, h['depcod'], depnam, h['remark'], float(totals[key])]
        if with_repair:
            note2 = (h['note2'] or '').strip()
            repair = f"{note2} {repair_types[note2]}" if note2 in repair_types else h['note2']
            row += [repair, h['note3']]
        rows.append(row)
    return rows

def getExOEINVHRows(queryset):
    # สร้างแถวของตารางใบขายเงินเชื่อ
    headers = list(queryset.values('docnum', 'comcod', 'docdate', 'cusnam', 'total', 'vatamt', 'netval'))
    comcods = {h['comcod'] for h in headers}

    items = defaultdict(list)
    for chunk in chunked({h['docnum'] for h in headers}):
        details = ExOEINVD.objects.using('pg_db').filter(docnum__in=chunk, comcod__in=comcods).order_by('docnum', 'seqnum').values('docnum', 'comcod', 'stkcod', 'stkdes')
        for d in details:
            items[(d['docnum'], d['comcod'])].append(f"{(d['stkcod'] or '').strip()} : {(d['stkdes'] or '').strip()}")

    return [
        [h['docnum'], h['docdate'], h['cusnam'], "\n".join(items[(h['docnum'], h['comcod'])]),
         float(h['total'] or 0), float(h['vatamt'] or 0), float(h['netval'] or 0)]
        for h in headers
    ]

def writeExSheet(workbook, title, columns, rows):
    # columns = [(หัวคอลัมน์, ชนิด)] ชนิด: text, date, money, multiline
    sheet = workbook.create_sheet(title=title)
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
    header_fill = PatternFill(start_color='24493D', end_color='24493D', fill_type='solid')

    sheet.append([name for name, _ in columns])
    for cell in sheet[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = thin_border
    sheet.freeze_panes = 'A2'

    if not rows:
        sheet.cell(row=2, column=1, value='ไม่มีข้อมูล')
        sheet.column_dimensions['A'].width = 20
        return

    for row in rows:
        sheet.append([v.strip() if isinstance(v, str) else v for v in row])
    last_row = sheet.max_row

    #คำนวนรวมทั้งสิ้น
    money_cols = [idx for idx, (_, kind) in enumerate(columns, start=1) if kind == 'money']
    if money_cols:
        total_row = last_row + 1
        sheet.cell(row=total_row, column=1, value='รวมทั้งสิ้น').font = Font(bold=True)
        for idx in money_cols:
            letter = get_column_letter(idx)
            cell = sheet.cell(row=total_row, column=idx, value=f'=SUM({letter}2:{letter}{last_row})')
            cell.font = Font(bold=True)
            cell.number_format = '#,##0.00'
        for idx in range(1, len(columns) + 1):
            sheet.cell(row=total_row, column=idx).border = thin_border

    # Set number format, กรอบ และความกว้างคอลัมน์
    for idx, (name, kind) in enumerate(columns, start=1):
        max_length = len(name)
        for r in range(2, last_row + 1):
            cell = sheet.cell(row=r, column=idx)
            cell.border = thin_border
            cell.alignment = Alignment(vertical='top', wrap_text=(kind == 'multiline'))
            if kind == 'date':
                cell.number_format = 'DD/MM/YYYY'
                length = 10
            elif kind == 'money':
                cell.number_format = '#,##0.00'
                length = len(f'{cell.value or 0:,.2f}')
            else:
                length = max((len(line) for line in str(cell.value or '').split('\n')), default=0)
            max_length = max(max_length, length)
        sheet.column_dimensions[get_column_letter(idx)].width = min(max_length + 2, 60)

def exportExcelExAll(request):
    active = request.session.get('company_code', 'ALL')

    # ถ้าไม่ได้เลือกวันที่ ให้ใช้เดือนปัจจุบัน (ข้อมูลทุกปีมีหลายแสนแถว export ไม่ไหว)
    start_date, end_date = get_month_start_end()
    params = request.GET.copy()
    params['start_created'] = request.GET.get('start_created') or start_date.isoformat()
    params['end_created'] = request.GET.get('end_created') or end_date.isoformat()

    # sheet ใบจ่ายภายใน-อะไหล่ ใช้ตัวกรองทั้งหมดของหน้า /ex/invoice/ ส่วน sheet อื่นใช้แค่ช่วงวันที่
    date_params = {k: params[k] for k in ('start_created', 'end_created')}

    iv = ExOESTNHFilter(params, queryset=getExQueryset(request, ExOESTNH, 'invoice_code', 'docdat')).qs
    oi_iv = ExOESTNHFilter(date_params, queryset=getExQueryset(request, ExOESTNH, 'oi_invoice_code', 'docdat')).qs
    soc = ExOEINVHFilter(date_params, queryset=getExQueryset(request, ExOEINVH, 'soc_code', 'docdate')).qs
    oi_soc = ExOEINVHFilter(date_params, queryset=getExQueryset(request, ExOEINVH, 'oi_soc_code', 'docdate')).qs

    iv_columns = [
        ('เลขที่เอกสาร', 'text'), ('วันที่จ่าย', 'date'), ('สินค้า', 'multiline'), ('exp คชจ.', 'text'),
        ('แผนกคชจ.', 'text'), ('หมายเหตุ', 'text'), ('จำนวนเงิน', 'money'),
    ]
    soc_columns = [
        ('เลขที่เอกสาร', 'text'), ('วันที่ขาย', 'date'), ('ลูกค้า', 'text'), ('สินค้า', 'multiline'),
        ('รวมเงิน', 'money'), ('vat', 'money'), ('จำนวนเงินทั้งสิ้น', 'money'),
    ]

    workbook = Workbook()
    workbook.remove(workbook.active)
    writeExSheet(workbook, 'ใบจ่ายสินค้าภายใน-อะไหล่', iv_columns + [('ประเภทการซ่อม', 'text'), ('เลขที่ใบแจ้งซ่อม', 'text')], getExOESTNHRows(iv, with_repair=True))
    writeExSheet(workbook, 'ใบจ่ายสินค้าภายใน-น้ำมัน', iv_columns, getExOESTNHRows(oi_iv, with_repair=False))
    writeExSheet(workbook, 'ใบขายเงินเชื่อ-อะไหล่', soc_columns, getExOEINVHRows(soc))
    writeExSheet(workbook, 'ใบขายเงินเชื่อ-น้ำมัน', soc_columns, getExOEINVHRows(oi_soc))

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Express All({active}).xlsx'
    workbook.save(response)
    return response

def sanitize_sheet_title(title):
    # Remove invalid characters and truncate to 30 characters
    return re.sub(r'[\\/*?:[\]]', '_', title)[:30]

def export_products(request):
    wb = Workbook()
    wb.remove(wb.active)  # Remove the default sheet

    headers = ['รหัสสินค้า', 'ชื่อสินค้า', 'หน่วย', 'สังกัด', '']

    products = Product.objects.select_related('unit', 'category', 'affiliated').all()

    # Group products by category
    category_map = {}
    for product in products:
        raw_category_name = product.category.name if product.category else 'ไม่ระบุหมวดหมู่'
        safe_category_name = sanitize_sheet_title(raw_category_name)
        if safe_category_name not in category_map:
            category_map[safe_category_name] = []
        category_map[safe_category_name].append(product)

    for sheet_name, category_products in category_map.items():
        ws = wb.create_sheet(title=sheet_name)

        # Show full category name as a merged header in row 1
        full_category_name = category_products[0].category.name if category_products[0].category else 'ไม่ระบุหมวดหมู่'
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=6)
        ws.cell(row=1, column=1, value=f"หมวดหมู่: {full_category_name}")
        ws.row_dimensions[1].height = 25

        # Write column headers on row 2
        ws.append(headers)

        for idx, product in enumerate(category_products, start=2):
            ws.cell(row=idx, column=1, value=product.id)
            ws.cell(row=idx, column=2, value=product.name)
            ws.cell(row=idx, column=3, value=product.unit.name if product.unit else '')
            ws.cell(row=idx, column=4, value=product.affiliated.name if product.affiliated else '')

            ws.row_dimensions[idx].height = 40

            if product.qr_code:
                img_path = os.path.join(settings.MEDIA_ROOT, product.qr_code.name)
                if os.path.exists(img_path):
                    img = XLImage(img_path)
                    img.width = 48
                    img.height = 48
                    img.anchor = f"E{idx}"
                    ws.add_image(img)

        # Optional column width settings
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['E'].width = 10

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    response = StreamingHttpResponse(
        output,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=products_by_category.xlsx'
    return response

def create_qr_code(request):
    products = Product.objects.all()

    for product in products:
        if not product.qr_code:
            # Create product QR code
            create_product_qr(product)

    return HttpResponse("QR codes generated.")


def create_product_qr(product):
    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=5,
        border=1,
    )
    qr.add_data(product.id)
    qr.make(fit=True)
    qrcode_img = qr.make_image(fill_color="black", back_color="white")

    # Crop the QR code image to remove the border
    image_data = qrcode_img.get_image()
    image_data = image_data.crop((2, 2, image_data.size[0] - 2, image_data.size[1] - 2))

    # Create a white canvas and paste the QR code on it
    canvas = Image.new('RGB', image_data.size, 'white')
    canvas.paste(image_data)

    # Save image to in-memory buffer
    buffer = BytesIO()
    canvas.save(buffer, format='PNG')
    buffer.seek(0)  # Rewind the buffer

    # Save to model
    filename = f'qr_code_{product.id}.png'
    product.qr_code.save(filename, File(buffer), save=True)

    # Close resources
    buffer.close()
    canvas.close()

@csrf_exempt
def maintenance_appsheet(request):
    err_log = ''
    if request.method == 'POST':
        try:
            data = json.loads(request.POST.get('data', '{}'))# <-- จุดนี้ ถ้า body ไม่ใช่ JSON จะ error

            column_car = data.get("column_car")
            column_car_tail = data.get("column_car_tail")
            column_name = data.get("column_name")
            column_broke_re = data.get("column_broke_re")
            column_car_st = data.get("column_car_st")
            column_ap_name = data.get("column_ap_name")
            column_ap_status = data.get("column_ap_status")
            column_mile = data.get("column_mile")
            column_id = data.get("column_id")
            column_uniq_code = data.get("column_uniq_code")
            column_comp = data.get("column_comp")

            column_car =  column_car.strip()
            column_name =  column_name.strip()
            column_comp = column_comp.strip().split()[0]
            
            try:
                comp = BaseBranchCompany.objects.get(code = column_comp)
            except BaseBranchCompany.DoesNotExist:
                comp = BaseBranchCompany.objects.get(code = 'S1')

            try:
                car = BaseCar.objects.get(name = column_car)
            except BaseCar.DoesNotExist:
                car = None
                err_log += "car : " + str(column_car) + ",\n"


            try:
                car_tail = BaseCar.objects.get(name = column_car_tail)
            except BaseCar.DoesNotExist:
                car_tail = None
                err_log += "car_tail : " + str(column_car_tail) + ",\n"

            try:
                name = User.objects.annotate(
                    full_name=Concat('first_name', Value(' '), 'last_name')
                ).get(full_name=column_name)
            except ObjectDoesNotExist:
                name = None
                err_log += "name : " + str(column_name) + ",\n"


            have_id = Maintenance.objects.filter(id = column_id).exists()
            if not have_id:
                # บันทึกลง MySQL ตามต้องการ
                Maintenance.objects.create(
                    id = column_id,
                    car = car,
                    car_tail = car_tail,
                    name = name,
                    broke_reason = column_broke_re,
                    car_state = column_car_st,
                    mile = column_mile,
                    branch_company = comp,
                    approve_status = column_ap_status,
                    err_log = err_log,
                )
                
                obj = Maintenance.objects.get(id = column_id)

                if "image1" in request.FILES and request.FILES["image1"]:
                    obj.image1 = request.FILES["image1"]

                if "image2" in request.FILES and request.FILES["image2"]:
                    obj.image2 = request.FILES["image2"]

                if "image3" in request.FILES and request.FILES["image3"]:
                    obj.image3 = request.FILES["image3"]

                if "image4" in request.FILES and request.FILES["image4"]:
                    obj.image4 = request.FILES["image4"]

                obj.save()

                return JsonResponse({"status": "success", "id": obj.id}, status=200)
            else:
                return JsonResponse({"status": "error", "message": "dupilcate id"}, status=400)
            
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
        
    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)

@csrf_exempt
def update_maintenance_appsheet(request):
    err_log = ''
    if request.method == 'POST':
        try:
            data = json.loads(request.POST.get('data', '{}'))# <-- จุดนี้ ถ้า body ไม่ใช่ JSON จะ error

            column_ap_name = data.get("column_ap_name")
            column_ap_status = data.get("column_ap_status")
            column_id = data.get("column_id")
            column_uniq_code = data.get("column_uniq_code")

            column_ap_name =  column_ap_name.strip()

            try:
                approve_name = User.objects.annotate(
                    full_name=Concat('first_name', Value(' '), 'last_name')
                ).get(full_name=column_ap_name)
            except ObjectDoesNotExist:
                approve_name = None
                err_log += "approve_name : " + str(column_ap_name) + ",\n"
            
            try:
                if column_ap_status == 'อนุมัติซ่อมบำรุง':
                    ma = Maintenance.objects.get(id = column_id)
                    ma.approve_name = approve_name
                    ma.approve_status = column_ap_status
                    ma.approve_update = datetime.datetime.now()
                    err_log += ma.err_log
                    ma.err_log = err_log
                    ma.save()
                    return JsonResponse({"status": "success", "id":"update approve status"}, status=200)
                
            except Maintenance.DoesNotExist:
                pass
            
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
        
    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)

@login_required(login_url='signIn')
def viewMA(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    data = Maintenance.objects.filter(is_cancel = False, is_complete__isnull = True, branch_company__code__in = company_in)

    #กรองข้อมูล
    myFilter = MaintenanceFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
        'mas':dataPage,
        'filter':myFilter,
        'ma_page': "tab-active",
        'ma_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "maintenance/viewMA.html", context)

@login_required(login_url='signIn')
def showMA(request, ma_id, mode):
    active = request.session.get('company_code', 'ALL')
    base_ma_type = BaseMAType.objects.all()

    ma = Maintenance.objects.get(id = ma_id)
    if ma.car:
        base_rp_type = BaseRepairType.objects.filter(Q(rq_type = ma.car.rq_type)| Q(rq_type = 4))
    else:
        base_rp_type = BaseRepairType.objects.filter(Q(rq_type = 2)| Q(rq_type = 4))

    page = MAPageMode(mode)
    show = MAShowMode(mode)

    maa_form = PurchaseOrderAddressCompanyForm(instance=ma)
    if request.method == 'POST' and 'btnformMAa' in request.POST:
        maa_form = PurchaseOrderAddressCompanyForm(request.POST, request.FILES, instance=ma)
        if maa_form.is_valid():
            maa_form.save()
            return redirect('showMA', ma_id = ma_id , mode = mode)
        
    #ถ้า user login เป็นจัดซื้อ
    isPurchasing = is_purchasing(request.user)
    #ถ้า user login เป็นจัดซื้อ
    isSupplies = is_supplies(request.user)
    isUploadeReceipt = False
    if isPurchasing or isSupplies:
        isUploadeReceipt = True

    context = {
        'ma':ma,
        'base_ma_type': base_ma_type,
        'base_rp_type': base_rp_type,
        'isUploadeReceipt':isUploadeReceipt,
        'maa_form': maa_form,
        page: "tab-active",
        show: "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }
    return render(request, 'maintenance/showMA.html',context)

@login_required(login_url='signIn')
def editMA(request, ma_id):
    active = request.session.get('company_code', 'ALL')

    ma = Maintenance.objects.get(id=ma_id)

    #ดึงร้านค้าและราคาใบสั่งซื้อ
    po_dist = None
    po_amount = None
    try:
        rq_id = Requisition.objects.filter(ma_id = ma_id)[:1].values('id')
        po_id = PurchaseOrderItem.objects.filter(item__requisition_id = rq_id)[:1].values('po__id')
        po = PurchaseOrder.objects.filter(id = po_id).first()
        if po:
            po_dist = po.distributor
            po_amount = po.amount
    except Requisition.DoesNotExist or PurchaseOrder.DoesNotExist:
        pass

    if request.method == 'POST':
        form = MaintenanceForm(request.POST, request.FILES, instance=ma)
        if form.is_valid():
            ma_form = form.save()
            try:
               rqs = Requisition.objects.filter(ma_id = ma_form.pk)
               for i in rqs:
                   i.repair_type = ma_form.repair_type
                   i.save()
            except Requisition.DoesNotExist:
                pass

            #กรณีที่ยังไม่บันทึกผู้จัดทำ
            if ma.organizer is None:
                ma.organizer = request.user
                ma.save()
            CDPmRoundItem(ma.id)
            return redirect('viewMA')
    else:
        form = MaintenanceForm(instance=ma, initial={'distributor': po_dist, 'amount': po_amount})

    context = {
        'ma':ma,
        'form':form,
        'ma_page': "tab-active",
        'ma_show': "show",
        active :"active show",
		"disableTab":"disableTab",
		"colorNav":"disableNav"
    }

    return render(request, "maintenance/editMA.html", context)

def cancelMA(request, ma_id):
    ma = Maintenance.objects.get(id = ma_id)
    #set ma ยกเลิกรายการจะไปอยู่ในประวัติ
    ma.is_cancel = True
    ma.save()
    return redirect('viewMA')

@login_required(login_url='signIn')
def autocompalte_maintenance(request):
    active = request.session.get('company_code', 'ALL')

    term = (request.GET.get('term') or '').strip()
    base = Maintenance.objects.filter(branch_company__code = active, is_cancel = False, is_complete__isnull = True)

    #แบบละเอียด (rich=1): ค้นได้ทั้งเลขที่ / ทะเบียนรถ / อาการเสีย หลายคำ และไม่พิมพ์ก็แสดงใบล่าสุด
    if request.GET.get('rich'):
        qs = base.select_related('car')
        for t in term.split():
            qs = qs.filter(Q(ref_no__icontains = t) | Q(car__code__icontains = t) | Q(car__name__icontains = t) | Q(broke_reason__icontains = t))
        qs = qs.order_by('-created')[:20]
        items = []
        for obj in qs:
            items.append({
                'value': obj.ref_no,
                'label': obj.ref_no,
                'car': f"{obj.car.code} : {obj.car.name}" if obj.car else '',
                'reason': obj.broke_reason or '',
                'date': (timezone.localtime(obj.created) if is_aware(obj.created) else obj.created).strftime('%d/%m/%Y') if obj.created else '',
            })
        return JsonResponse(items, safe=False)

    titles = list()
    if term:
        qs = base.filter(ref_no__icontains = term)[:15]
        for obj in qs:
            titles.append(obj.ref_no)
    return JsonResponse(titles, safe=False)

def searchDataMaintenance(request):
    id = None
    ref_no = None
    rq_type = None
    car_id = None
    car_text = None
    repair_type_id = None
    repair_type_name = None
    mile = None
    have_id = False
    if 'id_input' in request.GET:
        id_input = request.GET.get('id_input')

        try:
            qs = Maintenance.objects.get(ref_no = id_input)
            id = qs.id
            ref_no = qs.ref_no

            if qs.car.rq_type.id:
                rq_type = qs.car.rq_type.id
            if qs.car:
                car_id = qs.car.id
                car_text = f"{qs.car.code} : {qs.car.name}"
            if qs.repair_type:
                repair_type_id = qs.repair_type.id
                repair_type_name = qs.repair_type.name
            if qs.mile:
                mile = qs.mile

            have_id = True
        except Maintenance.DoesNotExist:
            pass

    data = {
        'id': id,
        'ref_no': ref_no,
        'rq_type': rq_type,
        'car_id': car_id,
        'car_text': car_text,
        'repair_type_id': repair_type_id,
        'repair_type_name': repair_type_name,
        'mile': mile,
        'have_id': have_id,
    }
    return JsonResponse(data)

def parse_sheet_time(value: str, tz="Asia/Bangkok"):
    if value:
        try:
            # 1) parse ISO string เป็น datetime UTC
            dt = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))

            # 2) แปลงจาก UTC → timezone ของ Spreadsheet
            tzinfo = pytz.timezone(tz)
            local_dt = dt.astimezone(tzinfo)

            # 3) ดึงเฉพาะเวลา
            t = local_dt.time()

            # 4) แปลงเป็น total_seconds ของวัน แล้วปัดเป็น nearest minute
            seconds = t.hour * 3600 + t.minute * 60 + t.second
            rounded_seconds = round(seconds, -1)   # ปัดเป็น 10 วินาที (หรือ -2 เพื่อปัดเป็นนาที)

            # 5) สร้าง time object ใหม่
            corrected_time = (datetime.datetime.min + datetime.timedelta(seconds=rounded_seconds)).time()

            return corrected_time
        except Exception as e:
            return None
        
def parse_decimal(value):
    try:
        if value in (None, '', ' ', 'null'):
            return Decimal(0)
        return Decimal(str(value))
    except Exception:
        return Decimal(0)
    
def parse_int(value):
    try:
        if value in (None, '', ' ', 'null'):
            return int(0)
        return int(str(value))
    except Exception:
        return int(0)

def parse_decimal_or_none(value):
    try:
        if value in (None, '', ' ', 'null'):
            return None
        return Decimal(str(value))
    except Exception:
        return None
    
@csrf_exempt
def carLogBook_appsheet(request):
    err_log = ''
    if request.method == 'POST':
        try:
            data = json.loads(request.POST.get('data', '{}'))# <-- จุดนี้ ถ้า body ไม่ใช่ JSON จะ error
            #print('data =========== '+ str(data))

            column_series = data.get("column_series")
            column_uniq_code = data.get("column_uniq_code")
            column_comp = data.get("column_comp")
            column_name = data.get("column_name")
            column_car_code = data.get("column_car_code")
            column_car = data.get("column_car")

            column_comp = column_comp.strip().split()[0]
            column_name =  column_name.strip()
            column_car_code =  column_car_code.strip()
            column_car =  column_car.strip()

            column_oil = parse_decimal(data.get("column_oil"))
            column_gas = parse_decimal(data.get("column_gas"))
            column_engine = parse_decimal(data.get("column_engine"))
            column_hydraulic = parse_decimal(data.get("column_hydraulic"))
            column_grease = parse_decimal(data.get("column_grease"))

            column_mile_start = parse_decimal_or_none(data.get("column_mile_start"))
            column_mile_end = parse_decimal_or_none(data.get("column_mile_end"))

            column_job1 = data.get("column_job1")
            column_start_job1 = parse_sheet_time(data.get("column_start_job1"))
            column_end_job1 = parse_sheet_time(data.get("column_end_job1"))

            column_job2 = data.get("column_job2")
            column_start_job2 = parse_sheet_time(data.get("column_start_job2"))
            column_end_job2 = parse_sheet_time(data.get("column_end_job2"))

            column_job3 = data.get("column_job3")
            column_start_job3 = parse_sheet_time(data.get("column_start_job3"))
            column_end_job3 = parse_sheet_time(data.get("column_end_job3"))

            column_job4 = data.get("column_job4")
            column_start_job4 = parse_sheet_time(data.get("column_start_job4"))
            column_end_job4 = parse_sheet_time(data.get("column_end_job4"))

            column_note = data.get("column_note")

            try:
                comp = BaseBranchCompany.objects.get(code = column_comp)
            except BaseBranchCompany.DoesNotExist:
                comp = BaseBranchCompany.objects.get(code = 'S1')
            
            car = BaseCar.objects.filter(
                Q(code=column_car_code) | Q(name=column_car)
            ).first()
            if not car:
                err_log += f"car code: {column_car_code}, car name: {column_car}\n"

            try:
                name = User.objects.annotate(
                    full_name=Concat('first_name', Value(' '), 'last_name')
                ).get(full_name=column_name)
            except ObjectDoesNotExist:
                name = None
                err_log += "name : " + str(column_name) + ",\n"


            have_id = CarLogbook.objects.filter(series = column_series , branch_company = comp).exists()
            if not have_id:
                try:
                    # บันทึกลง MySQL ตามต้องการ
                    CarLogbook.objects.create(
                        series = column_series,
                        car = car,
                        name = name,
                        branch_company = comp,

                        oil = column_oil,
                        gas = column_gas,
                        engine = column_engine,
                        hydraulic = column_hydraulic,
                        grease = column_grease,

                        mile_start = column_mile_start,
                        mile_end = column_mile_end,

                        job1 = column_job1,
                        start_job1 = column_start_job1,
                        end_job1 = column_end_job1,

                        job2 = column_job2,
                        start_job2 = column_start_job2,
                        end_job2 = column_end_job2,

                        job3 = column_job3,
                        start_job3 = column_start_job3,
                        end_job3 = column_end_job3,

                        job4 = column_job4,
                        start_job4 = column_start_job4,
                        end_job4 = column_end_job4,

                        note = column_note,
                        err_log = err_log,
                    )

                    obj = CarLogbook.objects.get(series = column_series , branch_company = comp)
                    if "image_mile" in request.FILES and request.FILES["image_mile"]:
                        obj.image_mile = request.FILES["image_mile"]
                    obj.save()

                except Exception as ex:
                    pass

                return JsonResponse({"status": "success", "series": column_series}, status=200)
            else:
                return JsonResponse({"status": "error", "message": "dupilcate id"}, status=400)
            
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
        
    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)
@csrf_exempt
def roi_carLogBook_appsheet(request):
    err_log = ''
    if request.method == 'POST':
        try:
            data = json.loads(request.POST.get('data', '{}'))# <-- จุดนี้ ถ้า body ไม่ใช่ JSON จะ error
            #print('data =========== '+ str(data))

            column_series = data.get("column_series")
            column_uniq_code = data.get("column_uniq_code")
            column_comp = data.get("column_comp")
            column_name = data.get("column_name")
            column_car = data.get("column_car")
            column_car_tail = data.get("column_car_tail")

            column_comp = column_comp.strip().split()[0]
            column_name =  column_name.strip()
            column_car =  column_car.strip()
            column_car_tail =  column_car_tail.strip()

            column_oil = parse_decimal(data.get("column_oil"))
            column_engine = parse_decimal(data.get("column_engine"))
            column_hydraulic = parse_decimal(data.get("column_hydraulic"))
            column_grease = parse_decimal(data.get("column_grease"))

            column_job1 = data.get("column_job1")
            column_mile_start_job1 = parse_decimal(data.get("column_mile_start_job1"))
            column_mile_end_job1 = parse_decimal(data.get("column_mile_end_job1"))

            column_job2 = data.get("column_job2")
            column_mile_start_job2 = parse_decimal(data.get("column_mile_start_job2"))
            column_mile_end_job2 = parse_decimal(data.get("column_mile_end_job2"))

            column_job3 = data.get("column_job3")
            column_mile_start_job3 = parse_decimal(data.get("column_mile_start_job3"))
            column_mile_end_job3 = parse_decimal(data.get("column_mile_end_job3"))

            column_job4 = data.get("column_job4")
            column_mile_start_job4 = parse_decimal(data.get("column_mile_start_job4"))
            column_mile_end_job4 = parse_decimal(data.get("column_mile_end_job4"))

            column_job5 = data.get("column_job5")
            column_mile_start_job5 = parse_decimal(data.get("column_mile_start_job5"))
            column_mile_end_job5 = parse_decimal(data.get("column_mile_end_job5"))

            column_job6 = data.get("column_job6")
            column_mile_start_job6 = parse_decimal(data.get("column_mile_start_job6"))
            column_mile_end_job6 = parse_decimal(data.get("column_mile_end_job6"))

            try:
                comp = BaseBranchCompany.objects.get(code = column_comp)
            except BaseBranchCompany.DoesNotExist:
                comp = BaseBranchCompany.objects.get(code = 'S1')

            try:
                car = BaseCar.objects.get(name = column_car)
            except BaseCar.DoesNotExist:
                car = None
                err_log += "car : " + str(column_car) + ",\n"

            try:
                car_tail = BaseCar.objects.get(name = column_car_tail)
            except BaseCar.DoesNotExist:
                car_tail = None
                err_log += "car_tail : " + str(column_car_tail) + ",\n"

            try:
                name = User.objects.annotate(
                    full_name=Concat('first_name', Value(' '), 'last_name')
                ).get(full_name=column_name)
            except ObjectDoesNotExist:
                name = None
                err_log += "name : " + str(column_name) + ",\n"

            have_id = CarLogbook.objects.filter(series = column_series , branch_company = comp).exists()
            if not have_id:
                try:
                    # บันทึกลง MySQL ตามต้องการ
                    CarLogbook.objects.create(
                        series = column_series,
                        car = car,
                        car_tail = car_tail,
                        name = name,
                        branch_company = comp,

                        oil = column_oil,
                        engine = column_engine,
                        hydraulic = column_hydraulic,
                        grease = column_grease,

                        job1 = column_job1,
                        mile_start_job1 = column_mile_start_job1,
                        mile_end_job1 = column_mile_end_job1,

                        job2 = column_job2,
                        mile_start_job2 = column_mile_start_job2,
                        mile_end_job2 = column_mile_end_job2,

                        job3 = column_job3,
                        mile_start_job3 = column_mile_start_job3,
                        mile_end_job3 = column_mile_end_job3,

                        job4 = column_job4,
                        mile_start_job4 = column_mile_start_job4,
                        mile_end_job4 = column_mile_end_job4,

                        job5 = column_job5,
                        mile_start_job5 = column_mile_start_job5,
                        mile_end_job5 = column_mile_end_job5,

                        job6 = column_job6,
                        mile_start_job6 = column_mile_start_job6,
                        mile_end_job6 = column_mile_end_job6,
                        err_log = err_log,

                    )

                    obj = CarLogbook.objects.get(series = column_series , branch_company = comp)
                    if "image_mile" in request.FILES and request.FILES["image_mile"]:
                        obj.image_mile = request.FILES["image_mile"]
                    obj.save()
                    
                except Exception as ex:
                    pass

                return JsonResponse({"status": "success", "series": column_series}, status=200)
            else:
                return JsonResponse({"status": "error", "message": "dupilcate id"}, status=400)
            
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)
        
    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)

@login_required(login_url='signIn')
def viewCL(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    #แท็ป ALL จะดึงใบบันทึกการใช้รถของทุกบริษัทที่ user มีสิทธิ์มองเห็น
    data = CarLogbook.objects.filter(branch_company__code__in = company_in).select_related('branch_company', 'car', 'name')

    visible = data

    #กรองข้อมูล
    myFilter = CarLogbookFilter(request.GET, queryset = data)
    data = myFilter.qs

    #ตรวจจับการคีย์ใบบันทึกการใช้รถที่ผิดปกติ ตามตัวกรองเดียวกัน (ใบก่อนหน้าต้องเป็นบริษัทที่ user มีสิทธิ์เห็น)
    has_date = request.GET.get('start_created') or request.GET.get('end_created')
    anomalies = detect_carlog_anomalies(anomaly_default_scope(data, has_date), visible)

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
        'cls':dataPage,
        'filter':myFilter,
        'anomalies': anomalies,
        'anomaly_default_days': None if has_date else ANOMALY_DEFAULT_DAYS,
        'is_all_comp': active == 'ALL',
        'cl_page': "tab-active",
        'cl_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "carLogbook/viewCL.html", context)

@login_required(login_url='signIn')
def viewCLMB(request):
    ucd = UserCarDepartment.objects.get(user = request.user.id)
    company = BaseBranchCompany.objects.get(code = ucd.in_comp.code)
    active = company.code
    user_in_comp = company.code

    data = CarLogbook.objects.filter(branch_company__code = active)

    #กรองข้อมูล
    myFilter = CarLogbookFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
        'cls':dataPage,
        'user_in_comp':user_in_comp,
        'filter':myFilter,
        'cl_page': "tab-active",
        'cl_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "carLogbook/viewCLMB.html", context)

#หาวันแรกของเดือนนี้
def startDateInMonth(day):
    dt = datetime.datetime.strptime(f"{day}", '%Y-%m-%d')
    result = dt.replace(day=1).date()
    return f"{result}"

#รหัสสินค้า express ของน้ำยาหม้อน้ำ / น้ำกลั่น (ไม่มี prefix เฉพาะเหมือนน้ำมัน)
CL_COOLANT_CODES = {'GE-G0-009', 'GE-G0-342', 'GE-G0-458', 'GE-G0-175', 'GE-G0-375', 'GE-G0-348', 'GE-G0-190'}
CL_DW_WATER_CODES = {'GE-G0-006', 'LB-G0-064'}

#ประเภทสินค้า (stktyp) ของ express แต่ละบริษัทสะกดไม่เหมือนกัน
CL_DIESEL_STKTYP = {'น้ำมันดีเซล', 'ดีเซล', 'น้ำมัน'}
CL_BENZINE_STKTYP = {'เบนซิล'}
CL_LUBE_STKTYP = {'น้ำมันหล่อลื่น', 'น้ำมันหล่อ', 'นำมันหล่อลื่น'}

def carLogFluidField(stkcod, stktyp):
    '''จับคู่รายการใบจ่ายสินค้าภายใน (ExOESTND) กับคอลัมน์น้ำมัน/ของเหลวของรายงานบันทึกการใช้รถ ไม่ตรงคอลัมน์ไหน = None
    ดู stktyp ก่อน: ดีเซล/เบนซิล ตัดสินจาก stktyp อย่างเดียว ส่วนน้ำมันหล่อลื่นแยกเป็นน้ำมันเครื่อง/ไฮโดรลิค/จารบี ด้วยรหัสสินค้า
    น้ำยาหม้อน้ำ/น้ำกลั่น ไม่มี stktyp ของตัวเอง (อยู่ใน อะไหล่ หรือว่าง) จึงดูจากรหัสสินค้า'''
    typ = (stktyp or '').strip()
    code = (stkcod or '').strip().upper()
    if typ in CL_DIESEL_STKTYP:
        return 'oil'
    if typ in CL_BENZINE_STKTYP:
        return 'gas'
    if typ in CL_LUBE_STKTYP:
        if code.startswith('OT-GL'):
            return 'engine'
        if code.startswith('OT-GH'):
            return 'hydraulic'
        if code.startswith('OT-GE'):
            return 'grease'
        return None  #น้ำมันเกียร์ เบรค พวงมาลัย ฯลฯ ไม่มีคอลัมน์
    if code in CL_COOLANT_CODES:
        return 'coolant'
    if code in CL_DW_WATER_CODES:
        return 'DW_water'
    return None

def getCarFluidsFromExpress(company_in, cars, start_date, end_date):
    '''ปริมาณน้ำมัน/ของเหลวที่จ่ายให้รถ จากใบจ่ายสินค้าภายในของ express (ExOESTNH/ExOESTND)
    ผูกกับรถด้วย ExOESTNH.remark = "ชื่อรถ:รหัสรถ" คืนค่า {(car_id, docdat): {field: ปริมาณรวม}}'''
    remark_to_car = {f"{car.name}:{car.code}": car.id for car in cars}
    result = defaultdict(lambda: defaultdict(Decimal))
    if not remark_to_car:
        return result

    #เอกสารอะไหล่ (invoice_code) และน้ำมัน (oi_invoice_code) ของบริษัทที่เลือก
    doc_q = Q()
    for b in BaseBranchCompany.objects.filter(code__in=company_in, affiliated__isnull=False).select_related('affiliated'):
        for prefix in {b.invoice_code, b.oi_invoice_code}:
            if prefix:
                doc_q |= Q(comcod=b.affiliated.name, docnum__startswith=prefix)
    if not doc_q:
        return result

    doc_key = {}  #(docnum, comcod) -> (car_id, docdat)
    for docnum, comcod, docdat, remark in ExOESTNH.objects.using('pg_db').filter(
        doc_q,
        docdat__range=(start_date, end_date),
        remark__in=list(remark_to_car),
    ).values_list('docnum', 'comcod', 'docdat', 'remark'):
        doc_key[(docnum, comcod.strip())] = (remark_to_car[remark], docdat)
    if not doc_key:
        return result

    comcods = {comcod for _, comcod in doc_key}
    docnums = list({docnum for docnum, _ in doc_key})
    for i in range(0, len(docnums), 1000):
        for docnum, comcod, stkcod, stktyp, ordqty in ExOESTND.objects.using('pg_db').filter(
            docnum__in=docnums[i:i + 1000],
            comcod__in=comcods,
        ).values_list('docnum', 'comcod', 'stkcod', 'stktyp', 'ordqty'):
            key = doc_key.get((docnum, comcod.strip()))
            field = carLogFluidField(stkcod, stktyp)
            if key and field and ordqty:
                result[key][field] += ordqty
    return result

def excelDailyCL(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    comp = BaseBranchCompany.objects.get(code = active)
    
    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None

    my_q = Q()
    if start_created is not None:
        my_q &= Q(created__gte = start_created)
    if end_created is not None:
        my_q &=Q(created__lte = end_created)
    my_q &=Q(branch_company__code__in = company_in)

    current_date_time = datetime.datetime.today()

    startDate = datetime.datetime.strptime(start_created or startDateInMonth(current_date_time.strftime('%Y-%m-%d')), "%Y-%m-%d").date()
    endDate = datetime.datetime.strptime(end_created or current_date_time.strftime('%Y-%m-%d'), "%Y-%m-%d").date()

    list_date = [startDate+timedelta(days=x) for x in range((endDate-startDate).days + 1)]

    #data = CarLogbook.objects.filter(my_q)
    
    car_all = CarLogbook.objects.filter(my_q).values_list('car', flat=True).distinct()
    cars = BaseCar.objects.filter(id__in = car_all)

    #น้ำมัน/ของเหลว ดึงจากใบจ่ายสินค้าภายในของ express แทนช่องที่คนขับกรอกในใบบันทึกการใช้รถ
    cl_sum_fields = ('oil', 'gas', 'engine', 'hydraulic', 'grease', 'coolant', 'DW_water')
    fluids_by_car_date = getCarFluidsFromExpress(company_in, cars, startDate, endDate)

    #ดึงใบบันทึกการใช้รถในช่วงวันที่ครั้งเดียว แล้วจัดกลุ่มตามรถใน python (เดิม query ทุกรถ x ทุกวัน ทำให้โหลดช้า)
    logs_by_car = defaultdict(list)
    for log in CarLogbook.objects.filter(
        car__in = car_all,
        created__range=(startDate, endDate),
        branch_company__code__in=company_in
    ).values(
        'id', 'car_id', 'created', 'mile_start', 'mile_end', 'note',
        'job1', 'job2', 'job3', 'job4', 'job5', 'job6',
        'name__first_name', 'name__last_name', 'branch_company__name',
    ).order_by('created', 'id'):
        log['full_name'] = f"{log['name__first_name'] or ''} {log['name__last_name'] or ''}"
        logs_by_car[log['car_id']].append(log)

    def sum_fluids(car_id, dates):
        #รวมน้ำมัน/ของเหลวของรถคันนี้ในวันที่ที่ส่งมา ไม่มีข้อมูล = None (เขียนเป็นช่องว่าง)
        result = {}
        for field in cl_sum_fields:
            values = [fluids_by_car_date[(car_id, d)][field] for d in dates
                      if (car_id, d) in fluids_by_car_date and field in fluids_by_car_date[(car_id, d)]]
            result[f'sum_{field}'] = sum(values) if values else None
        return result

    workbook = openpyxl.Workbook()

    # Define custom date style only once
    if "custom_datetime" not in workbook.named_styles:
        date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')
        workbook.add_named_style(date_style)

    red_font = Font(color="FF0000")  # Hex color for red

    # Define a thin border style
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    if cars:
        for car in cars:
            car_logs = logs_by_car.get(car.id, [])  #เรียงตาม created, id แล้ว

            #ผู้ขับ = ชื่อที่บันทึกบ่อยที่สุด
            driver_count = defaultdict(int)
            for log in car_logs:
                driver_count[log['full_name']] += 1
            driver_name = min(driver_count, key=lambda n: (-driver_count[n], n)) if driver_count else ''

            data_sum = sum_fluids(car.id, list_date)

            first_row = car_logs[0] if car_logs else None
            last_row = car_logs[-1] if car_logs else None

            #ชื่อบริษัทของใบบันทึกรถคันนี้ (แท็ป ALL อาจมีหลายบริษัท)
            comp_names = sorted({log['branch_company__name'] for log in car_logs if log['branch_company__name']})
            comp_name = ", ".join(comp_names) or comp.name

            if first_row and last_row:
                total_mile = last_row['mile_end'] - first_row['mile_start']
            else:
                total_mile = 0

            logs_by_date = defaultdict(list)
            for log in car_logs:
                logs_by_date[log['created']].append(log)
                            
            sheet = workbook.create_sheet(title=f"{car.code} {car.name}")
            sheet.cell(row=1, column=1, value='รายงานการใช้รถ').font = Font(bold=True)
            sheet.cell(row=2, column=1, value='หน่วยงาน')
            sheet.cell(row=3, column=1, value='ทะเบียนรถ')
            sheet.cell(row=4, column=1, value='ผู้ขับ')
            sheet.cell(row=6, column=1, value='วันที่ ' + str(startDate.strftime('%d/%m/%Y')) + " ถึง " + str(endDate.strftime('%d/%m/%Y'))) 

            sheet.cell(row=2, column=2, value=f"{comp_name}")
            sheet.cell(row=3, column=2, value=f"{car.name}")
            sheet.cell(row=4, column=2, value=f"{driver_name}")
            sheet.cell(row=3, column=12, value=f"{car.code}").font = Font(bold=True)
            
            sheet.cell(row=7, column=1, value='วันที่')
            #หัวกลุ่ม แถว 7 / ชื่อน้ำมันแต่ละช่อง แถว 8 (แบบเดียวกับ ระยะทาง เริ่มต้น/สิ้นสุด)
            sheet.cell(row=7, column=2, value='ปริมาณที่ใช้จาก Express')
            sheet.cell(row=8, column=2, value='น้ำมันโซล่า')
            sheet.cell(row=8, column=3, value='น้ำมันเบนซิล')
            sheet.cell(row=8, column=4, value='น้ำมันเครื่อง')
            sheet.cell(row=8, column=5, value='น้ำมันไฮโดรลิค')
            sheet.cell(row=8, column=6, value='จารบี')
            sheet.cell(row=8, column=7, value='น้ำยาหม้อน้ำ')
            sheet.cell(row=8, column=8, value='น้ำกลั่น')

            sheet.cell(row=7, column=9, value='ระยะทาง (เลขไมล์)')
            sheet.cell(row=7, column=11, value='รวม กม.')
            sheet.cell(row=7, column=12, value='รายละเอียดงาน')
            sheet.cell(row=7, column=13, value='หมายเหตุ')
            sheet.cell(row=7, column=14, value='ชื่อผู้ขับ')


            sheet.cell(row=8, column=9, value='เริ่มต้น')
            sheet.cell(row=8, column=10, value='สิ้นสุด')

            sheet.merge_cells(f'A1:L1')
            sheet.cell(row=1, column=1).alignment = Alignment(horizontal='center', vertical='center')

            sheet.merge_cells(f'A6:L6')
            sheet.merge_cells(f'A7:A8')
            sheet.merge_cells(f'B7:H7')
            sheet.cell(row=7, column=2).alignment = Alignment(horizontal='center')

            sheet.merge_cells(f'I7:J7')
            sheet.merge_cells(f'K7:K8')
            sheet.merge_cells(f'L7:L8')
            sheet.merge_cells(f'M7:M8')
            sheet.merge_cells(f'N7:N8')

            total_distance = 0
            row_index = 9
            for idl, ldate in enumerate(list_date):
                row_index += 1
                day_logs = logs_by_date.get(ldate, [])  #เรียงตาม id

                # aggregate sums
                data = sum_fluids(car.id, [ldate])

                # first and last records
                data_first = day_logs[0] if day_logs else None
                data_last = day_logs[-1] if day_logs else None

                # clean job text (เรียง id ล่าสุดก่อน ตาม ordering ของ CarLogbook)
                cleaned_notes = []
                for log in reversed(day_logs):
                    jobs = [log['job1'], log['job2'], log['job3'], log['job4'], log['job5'], log['job6']]
                    job_text = ", ".join([j for j in jobs if j])  # filter None/empty
                    cleaned_notes.append((log['note'], log['full_name'], job_text))

                # แยกเป็น string สำหรับเขียน Excel
                notes_text       = ", ".join([row[0] for row in cleaned_notes if row[0]])
                notes_name_text  = ", ".join([row[1] for row in cleaned_notes if row[1]])
                job_text         = ", ".join([row[2] for row in cleaned_notes if row[2]])

                # write date
                sheet.cell(row=idl+9, column=1, value=ldate).style = "custom_datetime"
                sheet.cell(row=idl+9, column=1).alignment = Alignment(horizontal='center')

                # write sums
                if data:
                    sheet.cell(row=idl+9, column=2, value=data['sum_oil'] or '')
                    sheet.cell(row=idl+9, column=3, value=data['sum_gas'] or '')
                    sheet.cell(row=idl+9, column=4, value=data['sum_engine'] or '')
                    sheet.cell(row=idl+9, column=5, value=data['sum_hydraulic'] or '')
                    sheet.cell(row=idl+9, column=6, value=data['sum_grease'] or '')
                    sheet.cell(row=idl+9, column=7, value=data['sum_coolant'] or '')
                    sheet.cell(row=idl+9, column=8, value=data['sum_DW_water'] or '')

                    sheet.cell(row=idl+9, column=12, value=job_text)
                    sheet.cell(row=idl+9, column=13, value=notes_text)
                    sheet.cell(row=idl+9, column=14, value=notes_name_text)

                # write mile_start and mile_end
                if data_first:
                    sheet.cell(row=idl+9, column=9, value=data_first['mile_start'])
                if data_last:
                    sheet.cell(row=idl+9, column=10, value=data_last['mile_end'])

                # write distance
                if data_first and data_last:
                    distance = data_last['mile_end'] - data_first['mile_start']
                    total_distance += distance
                    sheet.cell(row=idl+9, column=11, value=distance)
            
            sheet.cell(row=row_index, column=1, value='รวม')
            sheet.cell(row=row_index, column=2, value=data_sum['sum_oil'] or '')
            sheet.cell(row=row_index, column=3, value=data_sum['sum_gas'] or '')
            sheet.cell(row=row_index, column=4, value=data_sum['sum_engine'] or '')
            sheet.cell(row=row_index, column=5, value=data_sum['sum_hydraulic'] or '')
            sheet.cell(row=row_index, column=6, value=data_sum['sum_grease'] or '')
            sheet.cell(row=row_index, column=7, value=data_sum['sum_coolant'] or '')
            sheet.cell(row=row_index, column=8, value=data_sum['sum_DW_water'] or '')

            sheet.cell(row=row_index, column=10, value=total_mile)
            sheet.cell(row=row_index, column=11, value=total_distance)

            sheet.cell(row=2, column=4, value='รวมกม.')
            sheet.cell(row=3, column=4, value='เลขไมล์เริ่ม - เลขไมล์สิ้นสุด')
            sheet.cell(row=4, column=4, value='อัตราการสิ้นเปลืองน้ำมันจริง')

            sheet.cell(row=2, column=6, value=f'{total_mile}')
            sheet.cell(row=3, column=6, value=f'{total_distance}')

            if data_sum['sum_oil'] and  total_distance:
                num = data_sum['sum_oil'] / total_distance
                rate = round(num, 2)
                sheet.cell(row=4, column=6, value=f'{rate}')

            sheet.cell(row=2, column=9, value='กม.')
            sheet.cell(row=3, column=9, value='กม.')
            sheet.cell(row=4, column=9, value='ลิตร/กม.')

            for col in range(1, 15):  # columns 1 to 11 (A to K)
                col_letter = get_column_letter(col)
                if col > 11:
                    sheet.column_dimensions[col_letter].width = 40
                else:
                    sheet.column_dimensions[col_letter].width = 10
            
            # 2. Apply border to all cells from row 7 to last row (row_index)
            for row in range(7, row_index + 1):
                for col in range(1, 15):
                    cell = sheet.cell(row=row, column=col)
                    cell.border = thin_border

            # 3. Apply red font to the total row
            for col in [1,2,3,4,5,6,7,8,10,11]:  # only columns with totals
                sheet.cell(row=row_index, column=col).font = red_font

        workbook.remove(workbook['Sheet'])
    else:
        worksheet = workbook.active
        worksheet.cell(row=1, column=1, value='ไม่มีข้อมูลบันทึกปฎิบัติการโรงโม่ดือนนี้')

    # Save workbook into memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    size = output.getbuffer().nbytes

    # Generator to stream file in chunks
    def file_iterator(buffer, chunk_size=8192):
        while True:
            data = buffer.read(chunk_size)
            if not data:
                break
            yield data

    response = StreamingHttpResponse(
        file_iterator(output),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="Driver is report({active}).xlsx"'
    response["Content-Length"] = str(size)
    return response

@login_required(login_url='signIn')
def mobileMenu(request):
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)
        visible_tab = BaseVisible.objects.filter(userprofile = user_profile)
    except:
        visible_tab = None
    
    isStaff = False
    isMobile = False
    isPermission = False

    ###################### Mobile Menu ##################
    #มีสิทธิอนุมัติ pr, cp หรือ po
    try:
        user_profile = UserProfile.objects.get(user_id = request.user.id)
        isPermission = PositionBasePermission.objects.filter(position_id = user_profile.position_id).exists()
    except UserProfile.DoesNotExist or PositionBasePermission.DoesNotExist:
        pass

    for tab in visible_tab:
        if 'Category' in tab.name:
            isStaff = True
            break
        if 'Mobile' in tab.name:
            isMobile = True
            break

    #สังกัดบริษัทของคนนั้นๆ
    user_in_comp = None
    try:
        ucd = UserCarDepartment.objects.get(user = request.user.id)
        company = BaseBranchCompany.objects.get(code = ucd.in_comp.code)
        user_in_comp = company.code
    except:
        pass

    isApproveMA = False
    try:
        isApproveMA = ApproveCarDepartment.objects.filter(user = request.user.id).exists()
    except ApproveCarDepartment.DoesNotExist:
        pass

    isMobileMenu = False
    if isMobile and not isPermission and not isStaff:
        isMobileMenu = True

    context = {
        "disableTab":"disableTab",
        "colorNav":"disableNav",
        "user_in_comp": user_in_comp,
        "isApproveMA": isApproveMA,
        "isMobileMenu": isMobileMenu,
    }
    return render(request, "mobileApp/menu.html", context)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def createCL(request):
    ucd = UserCarDepartment.objects.get(user = request.user.id)
    company = BaseBranchCompany.objects.get(code = ucd.in_comp.code)
    active = company.code
    
    try:
        #ทะเบียนรถ default เป็นคันที่ผูกไว้กับ user (UserCarDepartment) เปลี่ยนเองได้
        form = CarLogbookForm(request.POST or None, initial={'branch_company': company, 'name': request.user, 'car': ucd.car})
        #ให้ user เลือกบริษัทที่ไปทำงานได้ (default เป็นบริษัทที่สังกัด)
        bc_field = form.fields['branch_company']
        bc_field.required = True
        bc_field.empty_label = None
        bc_field.label = 'บริษัทที่ไปทำงาน'
        bc_field.queryset = BaseBranchCompany.objects.exclude(code='ALL')
        bc_field.label_from_instance = lambda obj: f"{obj.code} : {obj.name}" if obj.name else obj.code
        bc_field.widget = forms.Select(choices=bc_field.choices, attrs={'class': 'form-control'})
        if form.is_valid():
            form = CarLogbookForm(request.POST or None, request.FILES)
            new_contact = form.save(commit=False)
            new_contact.save()

            messages.success(request, "เพิ่มบันทึกการใช้รถ " + str(new_contact.ref_no) + " เรียบร้อยแล้ว")
            return redirect('mobileMenu')
    except ValueError:
        pass

    context = {
        'form':form,
        'bound_car': ucd.car,
        'cl_page': "tab-active",
        'cl_show': "show",
        active :"active show",
        "disableTab":"disableTab",
        "colorNav":"disableNav"
    }
    return render(request, "carLogbook/createCL.html", context)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editCLRoi(request, cl_id):
    active = request.session.get('company_code', 'ALL')
    cl = CarLogbook.objects.get(id=cl_id)
    #แท็ป ALL ดูได้อย่างเดียว แก้ไขไม่ได้
    read_only = active == 'ALL'

    if request.method == 'POST' and read_only:
        messages.error(request, "แท็ป ALL ดูได้อย่างเดียว ไม่สามารถแก้ไขบันทึกการใช้รถได้")
        return redirect('viewCL')

    if request.method == 'POST':
        form = RoiCarLogbookForm(
            request.POST,
            request.FILES,
            instance=cl
        )
        if form.is_valid():
            new_contact = form.save()
            return redirect('viewCL')
    else:
        # ✅ ต้องส่ง request ด้วย
        form = RoiCarLogbookForm(instance=cl)

    context = {
        'form': form,
        'cl_page': "tab-active",
        'cl_show': "show",
        'cl_data': cl,
        'read_only': read_only,
        active: "active show",
        "disableTab": "disableTab",
        "colorNav": "disableNav"
    }
    return render(request, "carLogbook/editCLRoi.html", context)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editCL(request, cl_id):
    active = request.session.get('company_code', 'ALL')
    cl = CarLogbook.objects.get(id=cl_id)
    #แท็ป ALL ดูได้อย่างเดียว แก้ไขไม่ได้
    read_only = active == 'ALL'

    if request.method == 'POST' and read_only:
        messages.error(request, "แท็ป ALL ดูได้อย่างเดียว ไม่สามารถแก้ไขบันทึกการใช้รถได้")
        return redirect('viewCL')

    if request.method == 'POST':
        form = CarLogbookForm(
            request.POST,
            request.FILES,
            instance=cl
        )
        if form.is_valid():
            new_contact = form.save()
            return redirect('viewCL')
    else:
        # ✅ ต้องส่ง request ด้วย
        form = CarLogbookForm(instance=cl)

    context = {
        'form': form,
        'cl_page': "tab-active",
        'cl_show': "show",
        'cl_data': cl,
        'read_only': read_only,
        active: "active show",
        "disableTab": "disableTab",
        "colorNav": "disableNav"
    }
    return render(request, "carLogbook/editCL.html", context)

def cancelCL(request, cl_id):
    cl = CarLogbook.objects.get(id = cl_id)
    #set ma ยกเลิกรายการจะไปอยู่ในประวัติ
    cl.is_cancel = True
    cl.save()
    return redirect('viewCL')


def job_car_dep_autocomplete(request):
    term = request.GET.get("term")
    car_id = request.GET.get("car")
    #ucd = UserCarDepartment.objects.get(user = request.user.id)
    car = BaseCar.objects.get(id = car_id)
    
    jobs = BaseJobCarDep.objects.filter(name__icontains=term , car_dep = car.car_dep)[:20]
    results =   [
        {"label": p.name, "value": p.name} for p in jobs
    ]
    return JsonResponse(results, safe=False)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def createCLRoi(request):
    ucd = UserCarDepartment.objects.get(user = request.user.id)
    company = BaseBranchCompany.objects.get(code = ucd.in_comp.code)
    active = company.code
    
    try:
        form = RoiCarLogbookForm(request.POST or None, initial={'branch_company': company, 'name': request.user, 'car': ucd.car})
        if form.is_valid():
            form = RoiCarLogbookForm(request.POST or None, request.FILES)
            new_contact = form.save(commit=False)
            new_contact.save()

            messages.success(request, "เพิ่มบันทึกการใช้รถ " + str(new_contact.ref_no) + " เรียบร้อยแล้ว")
            return redirect('mobileMenu')
    except ValueError:
        pass

    context = {
        'form':form,
        'bound_car': ucd.car,
        'cl_page': "tab-active",
        'cl_show': "show",
        active :"active show",
        "disableTab":"disableTab",
        "colorNav":"disableNav"
    }
    return render(request, "carLogbook/createCLRoi.html", context)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def createMA(request):
    ucd = UserCarDepartment.objects.get(user = request.user.id)
    company = BaseBranchCompany.objects.get(code = ucd.in_comp.code)
    active = company.code
    
    try:
        form = CrMaintenanceForm(request, request.POST or None, initial={'branch_company': company, 'name': request.user, 'approve_status': 'ขออนุมัติซ่อมบำรุง', 'car': ucd.car})
        if request.method == 'POST':
            if form.is_valid():
                name_pm = request.POST['name_pm'] or None
                
                form = CrMaintenanceForm(request, request.POST or None, request.FILES)
                new_contact = form.save(commit=False)
                new_contact.save()

                if name_pm == '1':
                    ma_type = BaseMAType.objects.get(id = '04')
                    new_contact.ma_type = ma_type
                    new_contact.save()
                    createPmRoundItem(new_contact.id)

            messages.success(request, "เพิ่มบันทึกการแจ้งซ่อม " + str(new_contact.ref_no) + " เรียบร้อยแล้ว")
            return redirect('mobileMenu')
    except ValueError:
        pass

    #ถ้า user มีสิทธิ edit pr
    isChangeCarMa = is_change_car_ma(request.user)

    context = {
        'form':form,
        'ma_page': "tab-active",
        'ma_show': "show",
        'isChangeCarMa': isChangeCarMa,
        active :"active show",
        "disableTab":"disableTab",
        "colorNav":"disableNav"
    }
    return render(request, "maintenance/createMA.html", context)


def CDPmRoundItem(ma_id):
    have_pm = False
    try:
        have_pm = PmRoundItem.objects.filter(ma_id = ma_id).exists()
    except PmRoundItem.DoesNotExist:
        pass

    ma = Maintenance.objects.get(id = ma_id)
    if ma.ma_type.id == '04':
        if not have_pm:
            createPmRoundItem(ma_id)
    else:
        try:
            pm = PmRoundItem.objects.filter(ma_id = ma_id)
            pm.delete()
        except PmRoundItem.DoesNotExist:
            pass

def createPmRoundItem(ma_id):
    ma = Maintenance.objects.get(id = ma_id)
    obj = PmRoundItem.objects.create(
        car = ma.car,
        created = ma.created,
        update = datetime.datetime.now(),
        num_pm = ma.mile,
        ma_id = ma.id,
        ma_ref_no = ma.ref_no,
    )
    obj.save()

@login_required(login_url='signIn')
def viewMAApprove(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    # ได้รายการ car_dep และ branch_company ของ user นี้
    acdr = ApproveCarDepartment.objects.filter(user=request.user.id).values_list('car_dep', 'branch_company')

    # ดึงเฉพาะ car_dep ทั้งหมดเป็น list
    car_deps = [row[0] for row in acdr]

    # ดึงเฉพาะ branch_company ทั้งหมดเป็น list
    branch_companies = [row[1] for row in acdr]

    # ดึง user ที่อยู่ใน car_dep เหล่านั้น
    ucd = BaseCar.objects.filter(car_dep__in=car_deps).values_list('id', flat=True)

    # filter Maintenance ตามเงื่อนไข
    data = Maintenance.objects.filter(
        approve_status='ขออนุมัติซ่อมบำรุง',
        branch_company__in=branch_companies,
        car__in=ucd
    ).select_related('car', 'name', 'ma_type', 'branch_company')

    '''
    #กรองข้อมูล
    myFilter = MaintenanceFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)    
    '''

    context = {
        'mas':data,
        'ma_page': "tab-active",
        'ma_show': "show",
        "disableTab":"disableTab",
        "colorNav":"disableNav"
    }
    return render(request, "maintenanceApprove/viewMAApprove.html", context)

@login_required(login_url='signIn')
@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def editMAApprove(request, ma_id, mode):
    active = request.session.get('company_code', 'ALL')
    base_ma_type = BaseMAType.objects.all()

    ma = Maintenance.objects.get(id = ma_id)
    if ma.car:
        base_rp_type = BaseRepairType.objects.filter(Q(rq_type = ma.car.rq_type)| Q(rq_type = 4))
    else:
        base_rp_type = BaseRepairType.objects.filter(Q(rq_type = 2)| Q(rq_type = 4))

    page = MAPageMode(mode)
    show = MAShowMode(mode)

    if request.method == 'POST':
        post_status = request.POST['status'] or None

        if post_status == 'อนุมัติ':
            obj = Maintenance.objects.get(id = ma_id)
            obj.approve_status = 'อนุมัติซ่อมบำรุง'
            obj.approve_name_id = request.user.id
            obj.approve_update = datetime.datetime.now()
            obj.approve_note = (request.POST.get('approve_note') or '').strip() or None
            obj.save()
            messages.success(request, "อนุมัติแจ้งซ่อม " + str(obj.ref_no) + " เรียบร้อยแล้ว")
        return redirect('viewMAApprove')

    context = {
        'ma':ma,
        'base_ma_type': base_ma_type,
        'base_rp_type': base_rp_type,
        'ma_page': "tab-active",
        'ma_show': "show",
        "disableTab":"disableTab",
        "colorNav":"disableNav"
    }
    return render(request, 'maintenanceApprove/editMAApprove.html',context)

def searchExpenseDeptByJob(request):
    if 'job_id' in request.GET:
        job_id = request.GET.get('job_id')

        exd_job = BaseJobCarDep.objects.filter(id = job_id).values('expense_dept__id', 'expense_dept__name')
    data = {
        'exd_job_list': list(exd_job),
    }
    return JsonResponse(data)

def searchJobByCarDep(request):
    if 'car' in request.GET:
        car = request.GET.get('car')

        #bc_dep = BaseCar.objects.get(id = car)
        #job = BaseJobCarDep.objects.filter(car_dep = bc_dep.car_dep).values('id', 'name')
        job = BaseJobCarDep.objects.filter(~Q(car_dep_id = 4)).values('id', 'name') #เปลี่ยนให้ค้นหาได้ทุกรายละเอียดงาน ยกเว้น รถร้อยเกาะ
        
    data = {
        'job_list': list(job),
    }
    return JsonResponse(data)

def formatHourMinute(time):
    result = None
    if time:
       result = f'{time}'[:-3]
    return result

def format_duration(duration):
    result = None
    if duration:
        hours = duration // timedelta(hours=1)
        minutes = (duration % timedelta(hours=1)) // timedelta(minutes=1)
        result = f"{hours:02d}:{minutes:02d}"
    else:
        result = f"-"
    return result

def excelExpensesByCarLog(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    comp = BaseBranchCompany.objects.get(code = active)
    
    start_created = request.GET.get('start_created') or None
    end_created = request.GET.get('end_created') or None


    current_date_time = datetime.datetime.today()

    startDate = datetime.datetime.strptime(start_created or startDateInMonth(current_date_time.strftime('%Y-%m-%d')), "%Y-%m-%d").date()
    endDate = datetime.datetime.strptime(end_created or current_date_time.strftime('%Y-%m-%d'), "%Y-%m-%d").date()

    my_q = Q()
    if start_created is not None:
        my_q &= Q(created__gte = startDate)
    if end_created is not None:
        my_q &=Q(created__lte = endDate)
    my_q &=Q(branch_company__code__in = company_in)


    #data = CarLogbook.objects.filter(my_q)
    #แยกตามรถ + บริษัท เพื่อให้แท็ป ALL แสดงชื่อบริษัทและดึงค่าอะไหล่จากบริษัทของแถวนั้นๆ
    data = CarLogbook.objects.filter(my_q).values('car__id', 'car__code', 'car__name', 'branch_company__code', 'branch_company__name').distinct().order_by('branch_company__code', 'car__code')
    data = list(data)

    #ปริมาณที่ใช้ (น้ำมัน/ของเหลว) ดึงจากใบจ่ายสินค้าภายในของ express ตามบริษัทของแถวนั้น แทนช่องที่คนขับกรอกในใบบันทึกการใช้รถ
    fluid_fields = ('oil', 'gas', 'engine', 'hydraulic', 'grease', 'coolant', 'DW_water')
    car_ids_by_comp = defaultdict(set)
    for car in data:
        car_ids_by_comp[car['branch_company__code']].add(car['car__id'])
    fluids_total = {}  #(บริษัท, รถ) -> {field: ปริมาณรวม}
    for comp_code, car_ids in car_ids_by_comp.items():
        for (car_id, _docdat), sums in getCarFluidsFromExpress([comp_code], BaseCar.objects.filter(id__in=car_ids), startDate, endDate).items():
            total = fluids_total.setdefault((comp_code, car_id), defaultdict(Decimal))
            for field, qty in sums.items():
                total[field] += qty
    for car in data:
        sums = fluids_total.get((car['branch_company__code'], car['car__id']), {})
        for field in fluid_fields:
            car[f's_{field}'] = sums.get(field)
    row_comps = BaseBranchCompany.objects.select_related('affiliated').in_bulk(
        {car['branch_company__code'] for car in data}, field_name='code'
    )

    qs = CarLogbook.objects.filter(
        my_q,
        Q(exd_job1__isnull=False) |
        Q(exd_job2__isnull=False) |
        Q(exd_job3__isnull=False) |
        Q(exd_job4__isnull=False)
    ).values_list('exd_job1', 'exd_job2', 'exd_job3', 'exd_job4')

    # Flatten and remove None
    exd_ids = {exd for row in qs for exd in row if exd}

    exd_all = BaseExpenseDepartment.objects.filter(id__in=exd_ids).values('id', 'name')

    #ชั่วโมงทำงาน: ดึงใบบันทึกครั้งเดียวแล้วรวมใน python (เดิม query ทุกรถ x ทุกหน่วยงาน ทำให้โหลดช้า)
    dept_hours = defaultdict(timedelta)   #(บริษัท, รถ, หน่วยงาน) -> ชั่วโมงรวม
    total_hours = defaultdict(timedelta)  #(บริษัท, รถ) -> ชั่วโมงรวมทุกหน่วยงาน
    for log in CarLogbook.objects.filter(my_q).values(
        'branch_company__code', 'car_id',
        'exd_job1', 'exd_job2', 'exd_job3', 'exd_job4',
        'diff_time_job1', 'diff_time_job2', 'diff_time_job3', 'diff_time_job4',
    ):
        key = (log['branch_company__code'], log['car_id'])
        seen_dept = set()
        for j in range(1, 5):
            dept_id = log[f'exd_job{j}']
            diff = log[f'diff_time_job{j}']
            if dept_id is None:
                continue
            if diff is not None:
                total_hours[key] += diff
            #ใบเดียวที่มีหน่วยงานซ้ำหลายงาน นับเฉพาะงานแรกที่ตรง (เหมือน Case/When เดิม)
            if dept_id not in seen_dept:
                seen_dept.add(dept_id)
                if diff is not None:
                    dept_hours[key + (dept_id,)] += diff

    #ค่าอะไหล่: ดึงเอกสารจาก pg_db ครั้งเดียวต่อบริษัท แทนการ query ทุกแถว
    def car_remark(car):
        return f"{car['car__name']}:{car['car__code']}"

    parts_cost = {}  #(บริษัท, remark) -> ค่าอะไหล่รวม
    remarks_by_comp = defaultdict(set)
    for car in data:
        remarks_by_comp[car['branch_company__code']].add(car_remark(car))
    for comp_code, remarks in remarks_by_comp.items():
        row_comp = row_comps.get(comp_code)
        if not (row_comp and row_comp.invoice_code and row_comp.affiliated):
            continue
        docs_by_remark = defaultdict(set)
        for docnum, remark in (
            ExOESTNH.objects.using('pg_db')
            .filter(
                docnum__startswith=row_comp.invoice_code,
                comcod=row_comp.affiliated.name,
                docdat__range=(start_created, end_created),
                remark__in=remarks,
            )
            .values_list('docnum', 'remark')
        ):
            docs_by_remark[remark].add(docnum)
        all_docs = set().union(*docs_by_remark.values())
        doc_sums = {}
        if all_docs:
            doc_sums = dict(
                ExOESTND.objects.using('pg_db')
                .filter(comcod=row_comp.affiliated.name, docnum__in=all_docs)
                .values('docnum')
                .annotate(sum_other=Sum(Case(
                    When(Q(stktyp ='อะไหล่') | Q(stktyp ='พัสดุ'), then='trnval'),
                    output_field=models.DecimalField()
                )))
                .order_by()
                .values_list('docnum', 'sum_other')
            )
        for remark, docs in docs_by_remark.items():
            parts_cost[(comp_code, remark)] = sum((doc_sums.get(d) or Decimal(0) for d in docs), Decimal(0))

    workbook = openpyxl.Workbook()
    sheet = workbook.active

    # Define custom date style only once
    if "custom_datetime" not in workbook.named_styles:
        date_style = NamedStyle(name='custom_datetime', number_format='DD/MM/YYYY')
        workbook.add_named_style(date_style)

    # Define a thin border style
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    if data:
        title_comp = comp.affiliated.name_th if comp.affiliated else comp.name
        sheet.cell(row=1, column=1, value=f'สรุปค่าใช้จ่ายแต่ละหน่วยงาน ตามทะเบียนรถ {title_comp}').font = Font(bold=True)
        sheet.cell(row=2, column=1, value='วันที่ ' + str(startDate.strftime('%d/%m/%Y')) + " ถึง " + str(endDate.strftime('%d/%m/%Y')))
        sheet.cell(row=3, column=1, value='')

        row = []
        row.extend(['ลำดับที่', 'บริษัท', 'รหัส', 'ทะเบียนรถ', 'ปริมาณที่ใช้จาก Express', '', '', '', '', '', '', 'อะไหล่ + ค่าซ่อม'])
        row.extend(['จำนวนชั่วโมงทำงาน' for dept in exd_all])
        row.extend(['รวม'])
        sheet.append(row)

        row2 = []
        row2.extend(['ลำดับที่', 'บริษัท', 'รหัส', 'ทะเบียนรถ', 'น้ำมันโซล่า', 'น้ำเบนซิล', 'น้ำมันเครื่อง', 'น้ำมันไฮโดรลิค', 'จารบี', 'น้ำยาหม้อน้ำ', 'น้ำกลั่น', 'อะไหล่ + ค่าซ่อม'])
        row2.extend([dept['name'] for dept in exd_all])
        row2.extend(['รวม'])
        sheet.append(row2)

        sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=15 + len(exd_all))
        sheet.cell(row=1, column=1).alignment = Alignment(horizontal='center')
        sheet.merge_cells(start_row=2, start_column=1, end_row=2, end_column=15 + len(exd_all))
        sheet.cell(row=2, column=1).alignment = Alignment(horizontal='center')
        sheet.merge_cells(f'A4:A5')
        sheet.merge_cells(f'B4:B5')
        sheet.merge_cells(f'C4:C5')
        sheet.merge_cells(f'D4:D5')
        sheet.merge_cells(f'E4:K4')
        sheet.merge_cells(f'L4:L5')

        sheet.merge_cells(start_row=4, start_column=13, end_row=4, end_column=13 + len(exd_all))

        for idx, car in enumerate(data, start=1):
            key = (car['branch_company__code'], car['car__id'])
            row3 = []
            row3.extend([idx, car['branch_company__name'], car['car__code'], car['car__name'], car['s_oil'], car['s_gas'], car['s_engine'], car['s_hydraulic'], car['s_grease'], car['s_coolant'], car['s_DW_water']])

            #ใบจ่ายสินค้าภายใน - จ่ายอะไหล่ (ใช้บริษัทของแถวนั้น เพราะแท็ป ALL มีหลายบริษัท)
            sum_trnval = parts_cost.get((car['branch_company__code'], car_remark(car)), Decimal(0))
            row3.extend([sum_trnval])

            for dept in exd_all:
                row3.append(format_duration(dept_hours.get(key + (dept['id'],)) or None))

            row3.append(format_duration(total_hours.get(key) or None))
            sheet.append(row3)

        col_index = 14 + len(exd_all)
        row_index = 4 + len(data)
        for col in range(1, col_index):  # columns 1 to 11 (A to K)
            col_letter = get_column_letter(col)
            if col == 2:
                sheet.column_dimensions[col_letter].width = 25
            elif col > 11:
                sheet.column_dimensions[col_letter].width = 20
            else:
                sheet.column_dimensions[col_letter].width = 10
            
        # 2. Apply border to all cells from row 7 to last row (row_index)
        for row in range(4, row_index + 2):
            for col in range(1, col_index):
                cell = sheet.cell(row=row, column=col)
                cell.border = thin_border
                if isinstance(cell.value, (int, float, Decimal)) and col != 1:
                    cell.number_format = '#,##0.00'
                if row == 4 or row == 5:
                    cell.alignment = Alignment(horizontal='center')
    else:
        sheet.cell(row = 1, column = 1, value = f'ไม่มีข้อมูลรายงานสรุปค่าใช่จ่ายแต่ละหน่วยงาน ตามทะเบียนรถ')

    output = BytesIO()
    output.seek(0)
    
    response = HttpResponse(
        output.getvalue(), 
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=Driver is report summary({active}).xlsx'

    workbook.save(response)
    return response

#เลขไมล์สิ้นสุดของใบบันทึก: ใช้ mile_end (ใบร้อยเกาะ CarLogbook.save ตั้งเป็นไมล์จบเที่ยวที่มากที่สุดให้แล้ว)
#ถ้าไม่มี (ข้อมูลเก่า) ค่อยดูไมล์จบเที่ยวสุดท้ายที่กรอก
CL_MILE_END_FIELDS = ('mile_end', 'mile_end_job6', 'mile_end_job5', 'mile_end_job4', 'mile_end_job3', 'mile_end_job2', 'mile_end_job1')

def getCarLatestMile(car_id):
    '''เลขไมล์ล่าสุดของรถ จากใบบันทึกการใช้รถล่าสุดที่ไม่ถูกยกเลิกและมีเลขไมล์สิ้นสุด คืน (mile, ใบบันทึก) หรือ (None, None)'''
    logs = CarLogbook.objects.filter(car_id=car_id).exclude(is_cancel=True).order_by('-created', '-id').values(
        'ref_no', 'created', *CL_MILE_END_FIELDS
    )[:20]
    for log in logs:
        for field in CL_MILE_END_FIELDS:
            if log[field] is not None:
                return log[field], log
    return None, None

@login_required(login_url='signIn')
def carLatestMile(request):
    mile, log = getCarLatestMile(request.GET.get('id_car') or None)
    data = {'mile': None}
    if mile is not None:
        data = {
            'mile': f'{mile.normalize():f}',
            'created': log['created'].strftime('%d/%m/%Y'),
            'ref_no': log['ref_no'] or '',
        }
    return JsonResponse(data)

def searchPmRound(request):
    alert_pm = False
    if 'id_car' in request.GET and 'mile_end' in request.GET:
        id_car = request.GET.get('id_car')
        mile_end = request.GET.get('mile_end')

        try:
            car = BaseCar.objects.get(id = id_car)
            pm_item = PmRoundItem.objects.filter(car = id_car).order_by('-created').first()

            if car and pm_item:
                next_pm = car.pm_round + pm_item.num_pm
                if parse_decimal(mile_end) >= next_pm:
                    alert_pm = True
        except BaseCar.DoesNotExist or PmRoundItem.DoesNotExist:
            pass
             
    data = {
        'alert_pm': alert_pm,
        'next_pm': next_pm,
    }
    return JsonResponse(data)

@login_required(login_url='signIn')
def viewCLReport(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)
    #แท็ป ALL จะดึงใบบันทึกการใช้รถของทุกบริษัทที่ user มีสิทธิ์มองเห็น
    data = CarLogbook.objects.filter(branch_company__code__in = company_in).select_related('branch_company', 'car', 'name')

    #กรองข้อมูล
    myFilter = CarLogbookFilter(request.GET, queryset = data)
    data = myFilter.qs

    #สร้าง page
    p = Paginator(data, 10)
    page = request.GET.get('page')
    dataPage = p.get_page(page)

    context = {
        'cls':dataPage,
        'filter':myFilter,
        'is_all_comp': active == 'ALL',
        'rp_cl_page': "tab-active",
        'rp_cl_show': "show",
        active :"active show",
        "colorNav":"enableNav"
    }
    return render(request, "report/viewCL.html", context)


def exportExcelSummaryByDistributorFrequently(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    output = BytesIO()

    response = HttpResponse(
        content_type='application/ms-excel'
    )
    response['Content-Disposition'] = f'attachment; filename=Report_Distributor_By_Frequently({active}).xls'

    wb = xlwt.Workbook(encoding='utf-8')
    ws = wb.add_sheet('รายงานสรุปตามร้านค้าที่ซื้อบ่อย', cell_overwrite_ok=True)

    # Header
    row_num = 0
    font_bold = xlwt.XFStyle()
    font_bold.font.bold = True

    columns = [
        'รหัสร้านค้า',
        'ชื่อร้านค้า',
        'รวมส่วนลดสินค้า',
        'รวมเป็นเงิน',
        'ส่วนลดท้ายบิล',
        'จำนวนเงินหลังหักส่วนลด',
        'ค่าขนส่ง',
        'ภาษีมูลค่าเพิ่ม 7%',
        'รวมเป็นเงินทั้งสิ้น',
        'จำนวนครั่งที่สั่งซื้อ'
    ]

    for col_num, col_name in enumerate(columns):
        ws.write(row_num, col_num, col_name, font_bold)
        ws.col(col_num).width = 256 *17

    # Style
    font_normal = xlwt.XFStyle()
    decimal_style = xlwt.easyxf(num_format_str='#,##0.00')
    decimal_bold_style = xlwt.easyxf(
        'font: bold on',
        num_format_str='#,##0.00'
    )

    # ---------------- FILTER ----------------
    my_q = Q(po__approver_status = 2, po__is_cancel = False)

    # permission
    if not (is_view_report_all(request.user) and active == 'ALL'):
        my_q &= Q(po__branch_company__code__in=company_in)

    # ---------------- BASE QUERY ----------------
    # กรองด้วย filter ชุดเดียวกับหน้ารายงาน เพื่อให้ Excel ตรงกับผลที่กรองบนหน้าเว็บทุก field แล้วเอาเฉพาะ PO ที่มีรายการสินค้าตรงเงื่อนไข
    # ใช้ id__in เพื่อตัด join กับ purchaseorderitem ออกจาก queryset ที่ใช้ Sum ป้องกันค่าถูกคูณซ้ำตามจำนวนรายการสินค้า
    po_ids = PurchaseOrderItemFilter(request.GET, queryset = PurchaseOrderItem.objects.filter(my_q)).qs.values_list('po_id', flat=True).distinct()
    base_qs = PurchaseOrder.objects.filter(id__in=po_ids)

    # ---------------- DISCOUNT ----------------
    # discount เป็นข้อความ (บาท หรือ %) ใช้ Sum ใน database ไม่ได้ เพราะจะแปลง "10%" เป็น 10 บาท
    # จึงคำนวณเป็นบาทใน python แบบเดียวกับ calculateUnitDiscount() / calculateDiscount() ในหน้า PO
    # ส่วนลดสินค้า: % คิดจาก quantity x unit_price ของรายการนั้น (เฉพาะ PO ที่ผ่าน filter)
    item_discount_rows = defaultdict(list)
    for distributor_id, raw, quantity, unit_price in PurchaseOrderItem.objects.filter(po_id__in=po_ids).values_list(
        'po__distributor_id', 'discount', 'quantity', 'unit_price'
    ):
        item_discount_rows[distributor_id].append((raw, quantity, unit_price))
    item_discount_map = {k: _sum_item_discounts(v) for k, v in item_discount_rows.items()}

    # ส่วนลดท้ายบิล: % คิดจาก total_price ของ PO
    po_discount_rows = defaultdict(list)
    for distributor_id, raw, total_price in base_qs.values_list('distributor_id', 'discount', 'total_price'):
        po_discount_rows[distributor_id].append((raw, 1, total_price))
    po_discount_map = {k: _sum_item_discounts(v) for k, v in po_discount_rows.items()}

    # ---------------- MAIN QUERY ----------------
    rows = base_qs.values(
        'distributor__id',
        'distributor__name',
    ).annotate(
        s_total_price=Coalesce(Sum('total_price'), Value(0), output_field=models.DecimalField()),
        s_total_after_discount=Coalesce(Sum('total_after_discount'), Value(0), output_field=models.DecimalField()),
        s_freight=Coalesce(Sum('freight'), Value(0), output_field=models.DecimalField()),
        s_vat=Coalesce(Sum('vat'), Value(0), output_field=models.DecimalField()),
        s_amount=Coalesce(Sum('amount'), Value(0), output_field=models.DecimalField()),
        count=Count('id', distinct=True)
    ).order_by('-count')

    # ---------------- TOTAL SUMMARY ----------------
    total_data = base_qs.aggregate(
        sum_total_price=Sum('total_price'),
        sum_total_after_discount=Sum('total_after_discount'),
        sum_freight=Sum('freight'),
        sum_vat=Sum('vat'),
        sum_amount=Sum('amount'),
    )
    total_data['sum_discount'] = sum(po_discount_map.values(), Decimal('0'))
    total_item_discount = sum(item_discount_map.values(), Decimal('0'))

    # ---------------- WRITE DATA ----------------
    for row in rows:
        row_num += 1

        ws.write(row_num, 0, row['distributor__id'] or '', font_normal)
        ws.write(row_num, 1, row['distributor__name'] or '', font_normal)
        ws.write(row_num, 2, item_discount_map.get(row['distributor__id'], Decimal('0')), decimal_style)
        ws.write(row_num, 3, row['s_total_price'], decimal_style)
        ws.write(row_num, 4, po_discount_map.get(row['distributor__id'], Decimal('0')), decimal_style)
        ws.write(row_num, 5, row['s_total_after_discount'], decimal_style)
        ws.write(row_num, 6, row['s_freight'], decimal_style)
        ws.write(row_num, 7, row['s_vat'], decimal_style)
        ws.write(row_num, 8, row['s_amount'], decimal_style)
        ws.write(row_num, 9, row['count'], font_normal)

    # ---------------- FOOTER ----------------
    row_num += 1
    ws.write(row_num, 0, "รวมทั้งสิ้น", font_bold)
    ws.write(row_num, 2, total_item_discount, decimal_bold_style)
    ws.write(row_num, 3, total_data['sum_total_price'] or 0, decimal_bold_style)
    ws.write(row_num, 4, total_data['sum_discount'] or 0, decimal_bold_style)
    ws.write(row_num, 5, total_data['sum_total_after_discount'] or 0, decimal_bold_style)
    ws.write(row_num, 6, total_data['sum_freight'] or 0, decimal_bold_style)
    ws.write(row_num, 7, total_data['sum_vat'] or 0, decimal_bold_style)
    ws.write(row_num, 8, total_data['sum_amount'] or 0, decimal_bold_style)

    wb.save(response)
    return response

#button click auto uploade recive
def autoUploadeRecive(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    branch = BaseBranchCompany.objects.filter(code=active).first()
    if not branch or not branch.affiliated:
        return redirect('viewReceive')

    start_date = datetime.datetime(2026, 1, 1)

    all_po = PurchaseOrder.objects.filter(
        approver_status_id=2,
        is_cancel=False,
        branch_company__code=active,
        created__gte=start_date
    ).values_list('ref_no', flat=True)

    for po_ref_no in all_po:
        try:
            rc = ExAPTRNH.objects.using('pg_db').filter(
                ponum = po_ref_no,
                comcod = branch.affiliated.name
            ).order_by('docdat').first()

            if rc:
                po = PurchaseOrder.objects.get(ref_no = rc.ponum)
                po.is_receive = True
                po.receive_update = rc.docdat
                po.save()

                # -------- Rate Distributor --------
                try:
                    rd = RateDistributor.objects.filter(po=po).order_by('-id').first()

                    if rd:
                        if years_between(po.due_receive_update, rc.docdat) > 500:
                            durationRate = calculateDurationRate(
                                convertDateBEtoBC(str(rc.docdat)),
                                po.due_receive_update
                            )
                        else:
                            durationRate = calculateDurationRate(
                                rc.docdat,
                                po.due_receive_update
                            )

                        if all([
                            rd.price_rate,
                            rd.quantity_rate,
                            durationRate,
                            rd.service_rate,
                            rd.safety_rate
                        ]):
                            totalRate = calculateTotalRate(
                                rd.price_rate,
                                rd.quantity_rate,
                                durationRate,
                                rd.service_rate,
                                rd.safety_rate
                            )

                            grade_rate = calculateGradeRate(totalRate)

                            rd.duration_rate = durationRate
                            rd.total_rate = totalRate
                            rd.grade_id = grade_rate
                            rd.save()

                except Exception:
                    pass

            # -------- PO ITEM --------
            try:
                po_items = PurchaseOrderItem.objects.filter(po__ref_no=rc.ponum)

                for i in po_items:
                    i.is_receive = True
                    i.save()

                    try:
                        item = RequisitionItem.objects.get(id=i.item_id)
                        item.is_receive = True
                        item.save()
                    except RequisitionItem.DoesNotExist:
                        pass

            except Exception:
                pass

        except ExAPTRNH.DoesNotExist:
            pass
        
    return redirect('viewReceive')


#old send_1pm_summary อันใหม่เปลี่ยนเป็น url
def uploade_receive_3am(request):
    comp_all  = BaseBranchCompany.objects.all()
    three_months_ago = timezone.now() - timedelta(days=90)

    for comp in comp_all:
        if not comp.affiliated:
            continue

        all_po = PurchaseOrder.objects.filter(
            approver_status_id=2,
            is_receive=False,
            is_cancel=False,
            receive_update__isnull=True,
            branch_company=comp,
            created__gte=three_months_ago
        ).values_list('ref_no', flat=True)

        for po_ref_no in all_po:
            try:
                rc = ExAPTRNH.objects.using('pg_db').filter(
                    ponum = po_ref_no,
                    comcod = comp.affiliated.name
                ).order_by('docdat').first()

                if rc:
                    po = PurchaseOrder.objects.get(ref_no = rc.ponum)
                    po.is_receive = True
                    po.receive_update = rc.docdat
                    po.save()

                    # -------- Rate Distributor --------
                    try:
                        rd = RateDistributor.objects.filter(po=po).order_by('-id').first()

                        if rd:
                            if years_between(po.due_receive_update, rc.docdat) > 500:
                                durationRate = calculateDurationRate(
                                    convertDateBEtoBC(str(rc.docdat)),
                                    po.due_receive_update
                                )
                            else:
                                durationRate = calculateDurationRate(
                                    rc.docdat,
                                    po.due_receive_update
                                )

                            if all([
                                rd.price_rate,
                                rd.quantity_rate,
                                durationRate,
                                rd.service_rate,
                                rd.safety_rate
                            ]):
                                totalRate = calculateTotalRate(
                                    rd.price_rate,
                                    rd.quantity_rate,
                                    durationRate,
                                    rd.service_rate,
                                    rd.safety_rate
                                )

                                grade_rate = calculateGradeRate(totalRate)

                                rd.duration_rate = durationRate
                                rd.total_rate = totalRate
                                rd.grade_id = grade_rate
                                rd.save()

                    except Exception:
                        pass

                # -------- PO ITEM --------
                try:
                    po_items = PurchaseOrderItem.objects.filter(po__ref_no=rc.ponum)

                    for i in po_items:
                        i.is_receive = True
                        i.save()

                        try:
                            item = RequisitionItem.objects.get(id=i.item_id)
                            item.is_receive = True
                            item.save()
                        except RequisitionItem.DoesNotExist:
                            pass

                except Exception:
                    pass

            except ExAPTRNH.DoesNotExist:
                pass

    return HttpResponse("3AM sent upload receive (or skipped).")

# return date or datetime
def naive(value):
    if value is None:
        return None

    # ถ้าเป็น datetime (มีเวลา)
    if isinstance(value, datetime.datetime):
        return timezone.make_naive(value) if timezone.is_aware(value) else value

    # ถ้าเป็น date (ไม่มีเวลา) → ใช้ได้เลย
    if isinstance(value, datetime.date):
        return value

    return value

def exportExcelApprovePO(request):
    active = request.session.get('company_code', 'ALL')
    company_in = findCompanyIn(request)

    my_q = Q(approver_status = 2, is_cancel = False)

    #ถ้ามีสิทธิดูรายงานของบริษัททั้งหมด ในแท็ป ALL จะดึงรายงานของทุกๆบริษัทมา
    if  is_view_report_all(request.user) and active == 'ALL':
        pass
    else:
        my_q &=Q(branch_company__code__in = company_in)

    #กรองด้วย filter ชุดเดียวกับหน้ารายงาน เพื่อให้ Excel ตรงกับผลที่กรองบนหน้าเว็บทุก field
    myFilter = PurchaseOrderFilter(request.GET, queryset = PurchaseOrder.objects.filter(my_q))
    queryset = myFilter.qs.distinct().order_by('amount', 'id')#ใส่ distinct เพราะ filter ผ่าน purchaseorderitem ทำให้เบิ้ลรายการตาม items
    if not queryset.exists():
        return HttpResponse("No data to export.")


    # ดึง PO หลัก
    po_qs = queryset.annotate(
        pc_fullname=Concat(
            'stockman_user__first_name',
            Value(' '),
            'stockman_user__last_name'
        ),
        po_aprover=Concat(
            'approver_user__first_name',
            Value(' '),
            'approver_user__last_name'
        ),
        cp_examiner=Concat(
            'cp__examiner_user__first_name',
            Value(' '),
            'cp__examiner_user__last_name'
        ),

        cp_aprover=Concat(
            'cp__approver_user__first_name',
            Value(' '),
            'cp__approver_user__last_name'
        ),

        cp_special=Concat(
            'cp__special_approver_user__first_name',
            Value(' '),
            'cp__special_approver_user__last_name'
        ),


    ).values(
        'id', 'ref_no', 'created', 'pc_fullname',
        'branch_company__code', 'branch_company__name',
        'distributor', 'distributor__name',
        'due_receive_update', 'receive_update',
        'po_aprover', 'approver_update',
        'cp__created', 'cp__select_bidder_update',
        'cp_examiner', 'cp__examiner_update',
        'cp_aprover', 'cp__approver_update',
        'cp_special', 'cp__special_approver_update'
    )

    po_ids = [x['id'] for x in po_qs]

    # ดึง item ทั้งหมดทีเดียว (สำคัญมาก)
    items = PurchaseOrderItem.objects.filter(po_id__in=po_ids).values(
        'po_id',
        'item__requisit__pr_ref_no',
        'item__requisit',
        'item__urgency',
        'item__desired_date',
        'item__requisit__created',
    )

    # map ข้อมูล
    po_item_map = defaultdict(list)
    requisit_ids = set()

    for it in items:
        po_item_map[it['po_id']].append(it)
        if it['item__requisit']:
            requisit_ids.add(it['item__requisit'])

    # map pr 1
    pr_map = {
        pr['requisition']: pr
        for pr in PurchaseRequisition.objects.filter(
            requisition__in=requisit_ids
        ).annotate(
            pr_stockman=Concat(
                'stockman_user__first_name',
                Value(' '),
                'stockman_user__last_name'
            ), 
            pr_approve=Concat(
                'approver_user__first_name',
                Value(' '),
                'approver_user__last_name'
            )
        ).values(
            'requisition',
            'created',
            'approver_update',
            'pr_approve',
            'pr_stockman'
        )
    }

    # build data
    data = []

    for po in po_qs:
        items = po_item_map.get(po['id'], [])

        pr_ref = next((i['item__requisit__pr_ref_no'] for i in items if i['item__requisit__pr_ref_no']), None)

        requisit_id = next((i['item__requisit'] for i in items if i['item__requisit']), None)

        desired_date = next((i['item__desired_date'] for i in items if i['item__desired_date']), None)

        rq_created = next((i['item__requisit__created'] for i in items if i['item__requisit__created']), None)
        # map pr 2
        pr_data = pr_map.get(requisit_id, {})

        data.append({
            'เลขที่': po['ref_no'],
            'รหัสบริษัท': po['branch_company__code'],
            'บริษัท': po['branch_company__name'],
            'รหัสผู้จำหน่าย': po['distributor'],
            'ผู้จำหน่าย': po['distributor__name'],

            'วันที่ออกใบเบิก': rq_created,
            'เจ้าหน้าที่พัสดุ': naive(pr_data.get('pr_stockman')),
            'เลขที่ใบขอซื้อ': pr_ref,
            'วันที่ออกใบขอซื้อ': naive(pr_data.get('created')),
            'ผู้อนุมัติใบขอซื้อ': naive(pr_data.get('pr_approve')),
            'วันที่อนุมัติใบขอซื้อ': naive(pr_data.get('approver_update')),
            'เจ้าหน้าที่จัดซื้อ': po['pc_fullname'],

            'วันที่สร้างใบเปรียบเทียบ': naive(po['cp__created']),
            'วันที่เลือกร้านใบเปรียบเทียบ': naive(po['cp__select_bidder_update']),

            'วันที่ตรวจสอบใบเปรีบเทียบ': naive(po['cp__examiner_update']),
            'ผู้ตรวจสอบใบเปรีบเทียบ': naive(po['cp_examiner']),

            'วันที่อนุมัติใบเปรีบเทียบ': naive(po['cp__approver_update']),
            'ผู้อนุมัติใบเปรีบเทียบ': naive(po['cp_aprover']),

            'วันที่อนุมัติใบเปรีบเทียบพิเศษ': naive(po['cp__special_approver_update']),
            'ผู้อนุมัติใบเปรีบเทียบพิเศษ': naive(po['cp_special']),

            'วันที่ออกใบสั่ง': naive(po['created']),
            'วันที่อนุมัติใบสั่ง': naive(po['approver_update']),
            'ผู้อนุมัติใบสั่ง': po['po_aprover'],
            'วันที่กำหนดรับของ': naive(po['due_receive_update']),
            'รับของวันที่': naive(po['receive_update']),

            # คำนวณ
            'ระยะเวลาในการซื้อ': cal_days_between_nagative(
                po['receive_update'], desired_date
            ) if po['receive_update'] and desired_date else None,

            'ความล่าช้าในการรับของ': cal_days_between_nagative(
                po['receive_update'], po['due_receive_update']
            ) if po['receive_update'] and po['due_receive_update'] else None,
        })
 
    df1 = pd.DataFrame(data)

    data4 = {"เลขที่": ['ระยะเวลาในการซื้อ คือ วันที่ต้องการเทียบกับรับของวันที่', '', ''], "ผู้จำหน่าย": ['น้อยกว่า 0', 'เท่ากับ 0', 'มากกว่า 0'], "บริษัท": ['รับของช้ากว่าวันที่ต้องการ', 'รับของตรงกับวันที่ต้องการ', 'รับของเร็วกว่าวันที่ต้องการ']}
    df4 = pd.DataFrame(data4, index=[0, 1, 2])

    data5 = {"เลขที่": ['ความล่าช้าในการรับของ คือ วันที่กำหนดรับของเทียบกับรับของวันที่', '', ''], "ผู้จำหน่าย": ['น้อยกว่า 0', 'เท่ากับ 0', 'มากกว่า 0'], "บริษัท": ['รับของช้ากว่าวันที่กำหนดรับของ', 'รับของตรงกับวันที่กำหนดรับของ', 'รับของเร็วกว่าวันที่ต้องการ']}
    df5 = pd.DataFrame(data5, index=[0, 1, 2])

    frames = [df1, df4, df5]
    result = pd.concat(frames)

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=PO_Report_({active}).xlsx'

    with pd.ExcelWriter(response, engine='xlsxwriter', engine_kwargs={'options': {'strings_to_numbers': True}}) as writer:
        result.to_excel(writer, index=False)

    return response

####################################################
############# Api to DashboardApp ##################
####################################################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiOverviewDashboardAPP(request):
    api_urls = {
        'Api Overview Dashboard App':'/dashboard/app/api/',

        'GET Exp BaseCarType':'/exp/basecartype/api/',
        'GET Exp BaseMachineGroup':'/exp/basemachinegroup/api/',
        'GET Exp BaseRepairType':'/exp/baserepairtype/api/',
        'GET Exp BaseCarDepartment':'/exp/basecardepartment/api/',
        'GET Exp BaseCar':'/exp/basecar/api/',
        'GET Exp Car By Department And Branch Company All':'/all/car/department/api/between/<str:start_date>/<str:end_date>/',
        'GET Exp Repair All':'/all/exp/repair/api/between/<str:start_date>/<str:end_date>/',
        'GET Exp Work By Month All':'/all/exp/by/month/api/between/<str:start_date>/<str:end_date>/',
        'GET Exp Oil By Month All':'/all/exp/oil/by/month/api/between/<str:start_date>/<str:end_date>/',
        'GET Exp Unmatched All':'/all/exp/unmatched/api/between/<str:start_date>/<str:end_date>/',
        'GET Carlog Jobs All':'/all/carlog/jobs/api/between/<str:start_date>/<str:end_date>/',
    }
    return Response(api_urls)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpBaseCarType(request):
    queryset = BaseCarType.objects.all()
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = BaseCarTypeSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpBaseMachineGroup(request):
    """กลุ่มเครื่องจักร (ตาม Mockup Machine Maintenance) ให้ fleet dashboard ใช้กรอง/รวมยอด"""
    queryset = BaseMachineGroup.objects.all()
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = BaseMachineGroupSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpBaseRepairType(request):
    queryset = BaseCarType.objects.all()
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = BaseRepairTypeSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpBaseCarDepartment(request):
    queryset = BaseCarDepartment.objects.all()
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = BaseCarDepartmentSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpBaseCar(request):
    queryset = BaseCar.objects.values(
        'id',
        'code',  # dashboard ใช้แสดงช่อง "รหัส" ของรถ
        'name',
        'car_dep',
        'car_type',
        'machine_group',  # dashboard ใช้กรอง/รวมยอดตามกลุ่มเครื่องจักร
        'start_year',  # dashboard แสดงในตารางรายการรถ
        'brand',
        'car_model',
    )
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)
    return paginator.get_paginated_response(result_page)


def query_exp_car_all(start_date, end_date, b_com):

    sql = """
        SELECT DISTINCT UPPER(TRIM(nh.remark)) AS remark
        FROM "OESTND" nd
        JOIN "OESTNH" nh
            ON nd.docnum = nh.docnum
            AND nd.comcod = nh.comcod
        WHERE 
            nd.comcod = %s
            AND (nd.docnum LIKE %s OR nd.docnum LIKE %s)
            AND nh.docdat BETWEEN %s AND %s
            AND nh.note2 IS NOT NULL
            AND nh.remark IS NOT NULL
    """

    params = [
        b_com.affiliated.name,
        f"{b_com.invoice_code}%",
        f"{b_com.oi_invoice_code}%",
        start_date,
        end_date,
    ]

    with connections['pg_db'].cursor() as cursor:

        cursor.execute(sql, params)
        #print(cursor.mogrify(sql, params).decode())
        return [row[0] for row in cursor.fetchall()]

def parse_remarks(remarks):

    values = set()

    for txt in remarks:

        if not txt:
            continue

        txt = txt.upper().strip()

        # ✅ ถ้ามี :
        # เอาเฉพาะด้านหลัง :
        #
        # ผข8465:TT1 => TT1
        #
        if ':' in txt:
            txt = txt.split(':')[-1]

        txt = normalize_text(txt)

        if txt:
            values.add(txt)

    return values

''' work สุด
def normalize_text(txt):
    if not txt:
        return ''

    txt = txt.upper().strip()

    # ลบ -, space และอักขระพิเศษ
    txt = re.sub(r'[^A-Z0-9ก-๙]', '', txt)

    return txt
'''

# normalize_text / การจับคู่ remark กับ BaseCar ย้ายไปอยู่ที่ stock/car_match.py (import ไว้ด้านบน)

def get_cars_fast(car_dep, values):

    cars = BaseCar.objects.filter(
        car_dep=car_dep
    )

    matched_ids = set()

    for car in cars:

        car_name = normalize_text(car.name)
        car_code = normalize_text(car.code)

        # ✅ remark = code
        #
        # TT1 == TT1
        #
        if car_code in values:
            matched_ids.add(car.id)

        # ✅ remark = name
        #
        # ผข8465 == ผข8465
        #
        elif car_name in values:
            matched_ids.add(car.id)

        # ✅ remark = name + code
        #
        # ผข8465TT1 == ผข8465TT1
        #
        elif (car_name + car_code) in values:
            matched_ids.add(car.id)

    return BaseCar.objects.filter(id__in=matched_ids)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiCarByDepartment(request, start_date, end_date, comp, car_dep):

    b_com = BaseBranchCompany.objects.get(code=comp)

    # STEP 1
    remarks = query_exp_car_all(
        start_date,
        end_date,
        b_com
    )

    # STEP 2
    values = parse_remarks(remarks)

    # STEP 3
    queryset = get_cars_fast(
        car_dep,
        values
    )

    paginator = SmallResultsSetPagination()

    result_page = paginator.paginate_queryset(
        queryset,
        request
    )

    serializer = BaseCarSerializer(
        result_page,
        many=True
    )

    result = []

    for item in serializer.data:

        result.append({
            **item,
            "branch_company": comp,
            "car_dep": car_dep
        })

    return paginator.get_paginated_response(result)

###############################################################################
##################### ดึงทะเบียนรถตาม car_dep และ company ทั้งหมด ################
##############################################################################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiCarByDepartmentAll(request, start_date, end_date):

    result = []

    branch_companies = BaseBranchCompany.objects.filter(
        ~Q(code='ALL')
    )

    # จับคู่ remark กับรถแบบเดียวกับ API ค่าซ่อม/น้ำมัน (stock/car_match.py)
    cars = list(BaseCar.objects.values('id', 'code', 'name', 'car_dep_id'))
    name_map, code_map = build_car_maps(cars)

    for b_com in branch_companies:

        remarks = query_exp_car_all(
            start_date,
            end_date,
            b_com
        )

        matched = {}
        for remark in remarks:
            car = resolve_car(remark, name_map, code_map)
            # รถที่ยังไม่ได้ตั้งแผนกใน BaseCar ไม่อยู่ในแท็บแผนกใด (เหมือนเดิม)
            if car and car['car_dep_id'] is not None:
                matched[car['id']] = car

        for car in sorted(matched.values(), key=lambda c: (c['car_dep_id'], c['id'])):
            result.append({
                "id": car['id'],
                "code": car['code'],
                "name": car['name'],
                "branch_company": b_com.id,
                "car_dep": car['car_dep_id'],
            })

    return Response(result)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiCarByDepartment(request, start_date, end_date, comp, car_dep):

    b_com = BaseBranchCompany.objects.get(code=comp)

    # ✅ STEP 1: ดึง remark
    remarks = query_exp_car_all(start_date, end_date, b_com)

    # ✅ STEP 2: parse
    names, codes, pairs = parse_remarks(remarks)

    # ✅ STEP 3: query รถ
    queryset = get_cars_fast(car_dep, names, codes, pairs)

    # ✅ pagination
    paginator = SmallResultsSetPagination()
    result_page = paginator.paginate_queryset(queryset, request)

    serializer = BaseCarSerializer(result_page, many=True)
    result = []
    for item in serializer:
        result.append({
            item : 'item',
            "branch_comp": comp,
            "car_dep": car_dep
        })

    return paginator.get_paginated_response(serializer.data)

def query_exp_repair(start_date, end_date, b_com, valid_set):

    placeholders = ','.join(['%s'] * len(valid_set))

    sql = f"""
        SELECT 
            TRIM(nh.note2) AS note2,
            SUM(
                CASE 
                    WHEN nd.stkcod NOT LIKE 'OL%%' THEN nd.trnval 
                    ELSE 0 
                END
            ) AS sum_amount
        FROM "OESTND" nd
        JOIN "OESTNH" nh
            ON nd.docnum = nh.docnum
            AND nd.comcod = nh.comcod
        WHERE 
            nd.comcod = %s
            AND nd.docnum LIKE %s
            AND nh.docdat BETWEEN %s AND %s
            AND nh.note2 IS NOT NULL
            AND nh.remark IN ({placeholders})
        GROUP BY TRIM(nh.note2)
        ORDER BY note2
    """

    params = [
        b_com.affiliated.name,
        f"{b_com.invoice_code}%",
        start_date,
        end_date,
    ] + list(valid_set)

    with connections['pg_db'].cursor() as cursor:
        cursor.execute(sql, params)
        #print(cursor.mogrify(sql, params).decode())

        columns = [col[0] for col in cursor.description]
        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

#ตามประเภทการซ่อม
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpRepair(request, start_date, end_date, comp, car_dep):

    b_com = BaseBranchCompany.objects.get(code=comp)

    cars = BaseCar.objects.filter(car_dep = car_dep).annotate(
        name_code=Concat(F('name'), Value(':'), F('code'))
    )

    valid_set = set(
        list(cars.values_list('name', flat=True)) +
        list(cars.values_list('code', flat=True)) +
        list(cars.values_list('name_code', flat=True))
    )

    # 🚀 เรียก SQL เร็ว
    data = query_exp_repair(start_date, end_date, b_com, valid_set)

    # -------------------------
    # map repair type
    # -------------------------
    note2_ids = [d['note2'] for d in data if d['note2']]

    repair_map = {
        str(rt.id): rt.name
        for rt in BaseRepairType.objects.filter(id__in=note2_ids)
    }

    result = []
    for item in data:
        result.append({
            "rt_name": repair_map.get(item['note2']),
            "amount": float(item['sum_amount'] or 0)
        })

    # ✅ เรียงจากยอดมาก -> น้อย
    result = sorted(result, key=lambda x: x['amount'], reverse=True)

    return Response(result)

THAI_MONTHS = {
    '01': 'มกราคม',
    '02': 'กุมภาพันธ์',
    '03': 'มีนาคม',
    '04': 'เมษายน',
    '05': 'พฤษภาคม',
    '06': 'มิถุนายน',
    '07': 'กรกฎาคม',
    '08': 'สิงหาคม',
    '09': 'กันยายน',
    '10': 'ตุลาคม',
    '11': 'พฤศจิกายน',
    '12': 'ธันวาคม',
}

# =========================================
# query repair
# =========================================
def query_exp_repair_all(start_date, end_date, b_com):

    sql = f"""
            SELECT 
                TO_CHAR(nh.docdat, 'YYYY') AS year,
                TO_CHAR(nh.docdat, 'MM') AS month,

                TRIM(nh.remark) AS car_code,

                -- เลขใบแจ้งซ่อม ใช้หารถก่อน remark (stock/exp_car.py)
                TRIM(nh.note3) AS note3,

                CASE
                    WHEN nh.note2 IS NULL OR TRIM(nh.note2) = ''
                    THEN NULL
                    ELSE TRIM(nh.note2)
                END AS note2,

                SUM(
                    CASE 
                        WHEN nd.stkcod NOT LIKE 'OL%%'
                        THEN nd.trnval
                        ELSE 0
                    END
                ) AS sum_amount

            FROM "OESTND" nd

            JOIN "OESTNH" nh
                ON nd.docnum = nh.docnum
                AND nd.comcod = nh.comcod

            WHERE 
                nd.comcod = %s
                AND nd.docnum LIKE %s
                AND nh.docdat BETWEEN %s AND %s

            GROUP BY
                TO_CHAR(nh.docdat, 'YYYY'),
                TO_CHAR(nh.docdat, 'MM'),
                TRIM(nh.remark),
                TRIM(nh.note3),

                CASE
                    WHEN nh.note2 IS NULL OR TRIM(nh.note2) = ''
                    THEN NULL
                    ELSE TRIM(nh.note2)
                END

            ORDER BY
                year,
                month
    """

    params = [
        b_com.affiliated.name,
        f"{b_com.invoice_code}%",
        start_date,
        end_date,
    ]

    with connections['pg_db'].cursor() as cursor:

        cursor.execute(sql, params)

        #print(cursor.mogrify(sql, params).decode())

        columns = [col[0] for col in cursor.description]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]


# =========================================
# resolve car
# =========================================
def resolve_car_fast(
    remark,
    name_map,
    code_map,
    name_code_map=None
):
    # กติกาการจับคู่อยู่ที่ stock/car_match.py (name_code_map เก็บไว้ให้ signature เดิมใช้ได้)
    return resolve_car(remark, name_map, code_map)


###############################################################################
########## ดึงค่าใช้จ่ายและประเภทการซ่อม ตาม car_dep และ company ทั้งหมด ############
##############################################################################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiExpRepairAll(request, start_date, end_date):

    result = []

    # =========================================
    # preload branch company
    # =========================================
    branch_companies = list(
        BaseBranchCompany.objects.exclude(
            code='ALL'
        ).select_related('affiliated')
    )

    # =========================================
    # preload repair type
    # =========================================
    repair_map = {
        str(rt.id): rt.name
        for rt in BaseRepairType.objects.all()
    }

    # =========================================
    # preload all cars
    # =========================================
    all_cars = list(
        BaseCar.objects.all().values(
            'id',
            'name',
            'code',
            'car_dep'
        )
    )

    # =========================================
    # fast lookup maps (key normalize แล้ว: ภบ2100 / ภบ-2100 / ภบ 2100 ตรงกัน)
    # =========================================
    name_map, code_map = build_car_maps([
        {
            "id": c['id'],
            "name": c['name'],
            "code": (c['code'] or '').strip(),
            "car_dep": c['car_dep'],
        }
        for c in all_cars
    ])
    # =========================================
    # query ทุกบริษัทก่อน แล้วโหลดรถของใบแจ้งซ่อมใน note3 ครั้งเดียว
    # =========================================
    data_by_company = [
        (b_com, query_exp_repair_all(start_date, end_date, b_com))
        for b_com in branch_companies
    ]
    ma_cars = maintenance_cars(
        item['note3'] for _, data in data_by_company for item in data
    )

    for b_com, data in data_by_company:

        # หลายแถวอาจได้รถคันเดียวกัน (remark ต่างกัน/คีย์ผิด แต่ note3 ชี้ใบแจ้งซ่อมของคันนั้น) จึงรวมยอดใหม่
        totals = {}

        for item in data:

            # =========================================
            # resolve car: ใบแจ้งซ่อมใน note3 ก่อน แล้วค่อย remark
            # =========================================
            car_obj = resolve_exp_car(
                item['car_code'],
                item['note3'],
                ma_cars,
                name_map,
                code_map,
            )

            if not car_obj:
                continue

            note2 = item.get('note2')
            key = (item['year'], item['month'], car_obj['id'], note2)

            row = totals.get(key)
            if row is None:
                row = totals[key] = {
                    "month": item['month'],

                    "month_th": THAI_MONTHS.get(
                        item['month']
                    ),

                    "year": item['year'],

                    "car_id": car_obj['id'],

                    "car_code": car_obj['code'],

                    "note2": note2,

                    "rt_name": (
                        repair_map.get(str(note2))
                        if note2 else None
                    ),

                    "amount": 0.0,
                    "branch_company": b_com.id,
                    # =========================================
                    # ใช้ car_dep จริงจากรถ
                    # =========================================
                    "car_dep": car_obj['car_dep'],
                }

            row["amount"] += float(item['sum_amount'] or 0)

        result.extend(totals.values())

    return Response(result)


###############################################################################
########## ใบจ่ายอะไหล่รายใบ: dashboard ใช้นับการซ่อมของรถที่ไม่มีใบแจ้งซ่อม ##########
##############################################################################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiExpRepairDocsAll(request, start_date, end_date):
    """ใบจ่ายสินค้าภายใน-อะไหล่ รายใบ พร้อมรถที่จับคู่แล้ว (stock/exp_repair_docs.py)"""
    return Response(collect_repair_docs(start_date, end_date))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiExpIssueSummaryAll(request, start_date, end_date):
    """ยอดเบิกพัสดุ (อะไหล่ + น้ำมัน) แยกหมวดค่าใช้จ่าย ต่อบริษัท/เดือน/รถ (stock/exp_issue_summary.py)"""
    return Response(collect_issue_summary(start_date, end_date))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiExpIssueLinesAll(request, start_date, end_date):
    """บรรทัดใบเบิกพัสดุ (อะไหล่ + น้ำมัน) พร้อมรถ/หมวด ทีละบรรทัด (stock/exp_issue_summary.py)

    dashboard ดึงทีละเดือน ช่วงยาวเกิน 93 วันตอบ 400 กันข้อมูลก้อนใหญ่เกิน
    """
    try:
        start = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.datetime.strptime(end_date, "%Y-%m-%d").date()
    except ValueError:
        return Response({"detail": "รูปแบบวันที่ต้องเป็น YYYY-MM-DD"}, status=400)
    if end < start or (end - start).days > 93:
        return Response({"detail": "ช่วงวันที่ต้องไม่เกิน 93 วัน"}, status=400)
    return Response(collect_issue_lines(start, end))


###############################################################################
########## ค่าซ่อม/น้ำมันที่ remark จับคู่กับ BaseCar ไม่ได้ (ยังไม่ได้ตั้งค่า) #############
##############################################################################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiExpUnmatchedAll(request, start_date, end_date):
    """ให้ dashboard แสดงรายการที่ยังไม่ได้ตั้งค่าใน BaseCar แทนการทิ้งไปเฉย ๆ

    รวมต่อ (บริษัท, ปี, เดือน, remark) ใช้กติกาจับคู่เดียวกับ getapiExpRepairAll / getapiExpOilByMonthAll
    หน้า admin ของ BaseCar ("รายการที่ยังไม่ได้ตั้งค่า") ใช้ข้อมูลชุดเดียวกัน (stock/unmatched_cars.py)
    """
    result = [
        {**row, "month_th": THAI_MONTHS.get(row['month'])}
        for row in collect_unmatched(start_date, end_date)
    ]
    return Response(result)


###############################################################################
########## ดึงใบแจ้งซ่อมทั้งหมด สำหรับคำนวณ MTBF / MTTR ใน dashboard ############
##############################################################################
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiMaintenanceAll(request, start_date, end_date):

    rows = (
        Maintenance.objects
        .filter(
            is_cancel=False,
            car__isnull=False,
            created__date__range=(start_date, end_date),
        )
        .values(
            'id',
            'created',
            'chief_update',
            'mile',
            'ma_type',
            'car_state',
            'is_complete',
            'car_id',
            'car__car_dep',
            'branch_company',
        )
        .order_by('car_id', 'created')
    )

    result = []
    for r in rows:
        result.append({
            "id": r['id'],
            # วันเวลาที่แจ้งซ่อม = เวลาที่รถเสีย
            "created": r['created'].isoformat() if r['created'] else None,
            # วันเวลาที่หัวหน้าช่างปิดงาน = เวลาที่ซ่อมเสร็จ
            "chief_update": r['chief_update'].isoformat() if r['chief_update'] else None,
            "mile": r['mile'],
            "ma_type": r['ma_type'],
            "car_state": r['car_state'],
            "is_complete": r['is_complete'],
            "car_id": r['car_id'],
            "car_dep": r['car__car_dep'],
            "branch_company": r['branch_company'],
        })

    return Response(result)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiMaintenanceProcess(request, start_date, end_date):
    """เส้นทางเอกสารของใบแจ้งซ่อม (ใบขอเบิก, ใบขอซื้อ, เปรียบเทียบราคา, ใบสั่งซื้อ, รับของ)
    ให้ dashboard บอกได้ว่างานซ่อมที่ค้างอยู่ติดขั้นไหน ดู stock/maintenance_process.py
    """
    return Response(collect_maintenance_process(start_date, end_date))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiCarlogJobsAll(request, start_date, end_date):
    """ชั่วโมงทำงาน ระยะทาง และจำนวนเที่ยว แยกตามรถ แผนกค่าใช้จ่าย และรายละเอียดงาน
    จากบันทึกการใช้รถ ให้ fleet dashboard ดู stock/carlog_jobs.py
    """
    return Response(collect_carlog_jobs(start_date, end_date))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiCarlogLastMileAll(request):
    """เลขไมล์ล่าสุดของรถแต่ละคัน จากบันทึกการใช้รถ ให้ fleet dashboard ดู stock/carlog_jobs.py"""
    return Response(collect_last_miles())


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def getapiPoSpendSummaryAll(request, start_date, end_date):
    """ยอด PO สรุปตามบริษัท × เดือน × ประเภทค่าใช้จ่าย จำนวน PO น้ำมัน/ไม่ใช่น้ำมัน ช่วงมูลค่า
    และราคาน้ำมันตลาด ให้ Mine PO Spend Dashboard ดู stock/po_spend_summary.py
    """
    ensure_today_price()  # สำรองงานตั้งเวลา: dashboard sync ทุกเช้าจึงได้ราคาของวันนั้นเสมอ
    try:
        return Response(collect_po_spend_summary(start_date, end_date))
    except ValueError:
        return Response({'detail': 'วันที่ต้องเป็นรูปแบบ YYYY-MM-DD'}, status=400)


def query_exp_car_type(start_date, end_date, b_com):
    sql = f"""
        SELECT 
            TRIM(nh.remark) AS remark,
            SUM(
                CASE 
                    WHEN nd.stkcod NOT LIKE 'OL%%' THEN nd.trnval 
                    ELSE 0 
                END
            ) AS sum_amount
        FROM "OESTND" nd
        JOIN "OESTNH" nh
            ON nd.docnum = nh.docnum
            AND nd.comcod = nh.comcod
        WHERE 
            nd.comcod = %s
            AND nd.docnum LIKE %s
            AND nh.docdat BETWEEN %s AND %s
            AND nh.note2 IS NOT NULL
        GROUP BY TRIM(nh.remark)
        ORDER BY remark
    """

    params = [
        b_com.affiliated.name,
        f"{b_com.invoice_code}%",
        start_date,
        end_date,
    ]

    with connections['pg_db'].cursor() as cursor:
        cursor.execute(sql, params)
        #print(cursor.mogrify(sql, params).decode())

        columns = [col[0] for col in cursor.description]
        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

#ตามชนิดรถ/เครื่องจักร
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpCarType(request, start_date, end_date, comp, car_dep):

    b_com = BaseBranchCompany.objects.get(affiliated__name=comp)

    # 🚀 เรียก SQL เร็ว
    data = query_exp_car_type(start_date, end_date, b_com)

    grouped = defaultdict(float)

    for item in data:
        txt = item['remark']

        # หา car_type
        if ':' in txt:
            n, c = txt.split(':', 1)
            q = Q(name=n, code=c)
        else:
            q = Q(name=txt) | Q(code=txt)

        car_type = BaseCar.objects.filter(
            q,
            car_dep=car_dep
        ).values_list('car_type__name', flat=True).first()

        if car_type:
            grouped[car_type] += float(item['sum_amount'] or 0)

    result = [
        {
            "car_type": k,
            "amount": v
        }
        for k, v in grouped.items()
    ]

    return Response(result)

#ตามทะเบียนรถ/เครื่องจักร
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpByCar(request, start_date, end_date, comp, car_dep):

    b_com = BaseBranchCompany.objects.get(affiliated__name=comp)

    # 🚀 เรียก SQL เร็ว
    data = query_exp_car_type(start_date, end_date, b_com)

    grouped = defaultdict(float)

    for item in data:
        txt = item['remark']

        # หา car_type
        if ':' in txt:
            n, c = txt.split(':', 1)
            q = Q(name=n, code=c)
        else:
            q = Q(name=txt) | Q(code=txt)

        code_name = BaseCar.objects.filter(
            q,
            car_dep=car_dep
        ).annotate(
            code_name = Concat(F('code') ,Value(' '), F('name'))
        ).first()['code_name']


        if code_name:
            grouped[code_name] += float(item['sum_amount'] or 0)

    result = [
        {
            "code_name": k,
            "amount": v
        }
        for k, v in grouped.items()
    ]

    return Response(result)

#ตามประเภทใบขอเบิก รถ/เครื่องจักรหนัก groub by mount
def query_exp_by_month(start_date, end_date, b_com):
    sql = """
        SELECT 
            TRIM(nh.remark) AS remark,
            TO_CHAR(nh.docdat, 'YYYY-MM') AS month,
            SUM(
                CASE
                    WHEN nd.stkcod NOT LIKE 'OL%%' THEN nd.trnval
                    ELSE 0
                END
            ) AS sum_amount
        FROM "OESTND" nd
        JOIN "OESTNH" nh
            ON nd.docnum = nh.docnum
            AND nd.comcod = nh.comcod
        WHERE 
            nd.comcod = %s
            AND nd.docnum LIKE %s
            AND nh.docdat BETWEEN %s AND %s
            AND nh.note2 IS NOT NULL
        GROUP BY TO_CHAR(nh.docdat, 'YYYY-MM'), TRIM(nh.remark)
        ORDER BY month
    """

    params = [
        b_com.affiliated.name,
        f"{b_com.invoice_code}%",
        start_date,
        end_date,
    ]

    with connections['pg_db'].cursor() as cursor:
        cursor.execute(sql, params)

        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


#ตาม car_dep รถ/เครื่องจักรหนัก groub by mount (ค่าอะไหล่ + น้ำมันหล่อลื่น)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def apiExpByMonth(request, start_date, end_date, comp, car_dep):

    b_com = BaseBranchCompany.objects.get(affiliated__name=comp)

    data = query_exp_by_month(start_date, end_date, b_com)

    grouped = defaultdict(float)

    for item in data:
        txt = item['remark']
        month = item['month']   # มาจาก SQL TO_CHAR(nh.docdat,'YYYY-MM')

        # หา car_type
        if ':' in txt:
            n, c = txt.split(':', 1)
            q = Q(name=n, code=c)
        else:
            q = Q(name=txt) | Q(code=txt)

        is_car = BaseCar.objects.filter(
            q,
            car_dep=car_dep,
        ).first()

        # ถ้าตรงเงื่อนไข ให้รวมตามเดือน
        if is_car:
            grouped[month] += float(item['sum_amount'] or 0)

    result = [
        {
            "month": k,
            "amount": round(v, 2)
        }
        for k, v in grouped.items()
    ]

    return Response(result)

#น้ำมัน รถ/เครื่องจักรหนัก groub by mount
def query_exp_oil_by_month(start_date, end_date, b_com, valid_set):
    placeholders = ','.join(['%s'] * len(valid_set))

    sql = f"""
        SELECT 
            TRIM(nh.remark) AS remark,
            TO_CHAR(nh.docdat, 'YYYY-MM') AS month,
            SUM(
                CASE
                    WHEN nd.stktyp = 'น้ำมันดีเซล' THEN nd.ordqty
                    ELSE 0
                END
            ) AS sum_qty
        FROM "OESTND" nd
        JOIN "OESTNH" nh
            ON nd.docnum = nh.docnum
            AND nd.comcod = nh.comcod
        WHERE 
            nd.comcod = %s
            AND nd.docnum LIKE %s
            AND nh.docdat BETWEEN %s AND %s
            AND nh.remark IN  ({placeholders})
        GROUP BY TO_CHAR(nh.docdat, 'YYYY-MM'), TRIM(nh.remark)
        ORDER BY remark, month
    """

    params = [
        b_com.affiliated.name,
        f"{b_com.oi_invoice_code}%",
        start_date,
        end_date,
    ] + list(valid_set)

    with connections['pg_db'].cursor() as cursor:
        cursor.execute(sql, params)

        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
#ตามประเภทใบขอเบิก รถ/เครื่องจักรหนัก groub by mount
# ---------------------------------------
# API
# ---------------------------------------
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def apiExpOilByMonth(request, start_date, end_date, comp, car_dep):
    startDate = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
    endDate = datetime.datetime.strptime(end_date, "%Y-%m-%d").date()

    b_com = BaseBranchCompany.objects.get(affiliated__name=comp)

    # -------------------------
    # รถทั้งหมด
    # -------------------------
    cars = BaseCar.objects.filter(car_dep=car_dep).only("name", "code")

    car_names = set(cars.values_list("name", flat=True))
    car_codes = set(cars.values_list("code", flat=True))
    car_ids   = list(cars.values_list("id", flat=True))

    valid_set = car_names | car_codes | {
        f"{c.name}:{c.code}" for c in cars
    }

    # -------------------------
    # ดึงน้ำมัน
    # -------------------------
    data = query_exp_oil_by_month(start_date, end_date, b_com, valid_set)

    # -------------------------
    # ดึง CarLogbook ทั้งหมดใน range เดียว — 1 query แทน N*2
    # -------------------------
    logbooks = (
        CarLogbook.objects
        .filter(
            car_id__in=car_ids,
            created__gte=startDate,   # ✅ use parsed date objects, not raw strings
            created__lte=endDate,
        )
        .values("car_id", "created", "mile_start", "mile_end")
        .order_by("created")
    )

    # Build lookup: (car_id, "YYYY-MM") -> [logbook, ...]
    from collections import defaultdict
    logbook_map = defaultdict(list)
    for lb in logbooks:
        key = (lb["car_id"], lb["created"].strftime("%Y-%m"))
        logbook_map[key].append(lb)

    # car lookup: name -> id, code -> id
    car_lookup = {}
    for c in cars:
        car_lookup[c.name] = c.id
        car_lookup[c.code] = c.id

    # -------------------------
    # Group qty + km
    # -------------------------
    grouped_qty = defaultdict(float)
    grouped_km  = defaultdict(float)

    for item in data:
        txt   = item["remark"]
        month = item["month"]

        # Resolve car_id from remark
        if ":" in txt:
            n, c = txt.split(":", 1)
            car_id = car_lookup.get(n) or car_lookup.get(c)
        else:
            car_id = car_lookup.get(txt)

        if car_id:
            entries = logbook_map.get((car_id, month), [])
            if entries:
                diff_km = entries[-1]["mile_end"] - entries[0]["mile_start"]
                grouped_km[month] += float(diff_km)

        grouped_qty[month] += float(item["sum_qty"] or 0)

    # -------------------------
    # Result
    # -------------------------
    result = [
        {
            "month": month,
            "sum_liter": round(grouped_qty[month], 2),
            "sum_km":    round(grouped_km[month], 2),
            "liter_per_km": round(grouped_qty[month] / grouped_km[month], 4)
                            if grouped_km[month] else 0,
        }
        for month in sorted(grouped_qty.keys())
    ]

    return Response(result)


def query_exp_oil_by_month_all(start_date, end_date, b_com):

    sql = f"""
        SELECT
            TRIM(nh.remark) AS remark,
            TO_CHAR(nh.docdat, 'YYYY') AS year,
            TO_CHAR(nh.docdat, 'MM') AS month,
            TO_CHAR(nh.docdat, 'YYYY-MM') AS year_month,

            SUM(
                CASE
                    WHEN nd.stktyp = 'น้ำมันดีเซล'
                    THEN nd.ordqty
                    ELSE 0
                END
            ) AS sum_qty

        FROM "OESTND" nd
        JOIN "OESTNH" nh
            ON nd.docnum = nh.docnum
            AND nd.comcod = nh.comcod

        WHERE
            nd.comcod = %s
            AND nd.docnum LIKE %s
            AND nh.docdat BETWEEN %s AND %s

        GROUP BY
            TRIM(nh.remark),
            TO_CHAR(nh.docdat, 'YYYY'),
            TO_CHAR(nh.docdat, 'MM'),
            TO_CHAR(nh.docdat, 'YYYY-MM')

        ORDER BY year_month
    """

    params = [
        b_com.affiliated.name,
        f"{b_com.oi_invoice_code}%",
        start_date,
        end_date,
    ]

    with connections["pg_db"].cursor() as cursor:
        cursor.execute(sql, params)

        columns = [col[0] for col in cursor.description]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]


###############################################################################
########## ดึงค่าใช้จ่ายน้ำมัน ตาม car_dep และ company ทั้งหมด #######################
##############################################################################
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def getapiExpOilByMonthAll(request, start_date, end_date):

    startDate = datetime.datetime.strptime(
        start_date,
        "%Y-%m-%d"
    ).date()

    endDate = datetime.datetime.strptime(
        end_date,
        "%Y-%m-%d"
    ).date()

    result = []

    # =====================================================
    # COMPANY
    # =====================================================
    branch_companies = (
        BaseBranchCompany.objects
        .exclude(code = "ALL")
        .select_related("affiliated")
    )

    # =====================================================
    # preload cars
    # =====================================================
    all_cars = list(
        BaseCar.objects.all().values(
            "id",
            "name",
            "code",
            "car_dep_id",
        )
    )

    # =====================================================
    # lookup maps
    # =====================================================
    # กติกาเดียวกับ API ค่าซ่อม (stock/car_match.py)
    name_map, code_map = build_car_maps([
        {
            "id": c["id"],
            "name": c["name"],
            "code": c["code"],
            "car_dep_id": c["car_dep_id"],
        }
        for c in all_cars
    ])

    name_code_map = {}

    # =====================================================
    # LOOP COMPANY
    # =====================================================
    for b_com in branch_companies:

        # =================================================
        # QUERY SQL FIRST
        # =================================================
        oil_data = query_exp_oil_by_month_all(
            start_date,
            end_date,
            b_com
        )

        if not oil_data:
            continue

        # =================================================
        # resolve car ก่อน
        # =================================================
        oil_rows = []

        used_car_ids = set()

        for item in oil_data:

            car_obj = resolve_car_fast(
                item["remark"],
                name_map,
                code_map,
                name_code_map
            )

            # =============================================
            # ถ้าไม่เจอรถ
            # =============================================
            if not car_obj:
                continue

            # =============================================
            # นับรวมแม้ไม่มี car_dep (ไม่ข้าม)
            # =============================================
            used_car_ids.add(
                car_obj["id"]
            )

            oil_rows.append({
                "item": item,
                "car": car_obj,
            })

        if not used_car_ids:
            continue

        # =================================================
        # LOAD LOGBOOK เฉพาะรถที่มีใน SQL
        # =================================================
        logbooks = (
            CarLogbook.objects
            .filter(
                branch_company=b_com,
                car_id__in=used_car_ids,
                created__gte=startDate,
                created__lte=endDate,
            )
            .values(
                "car_id",
                "created",
                "mile_start",
                "mile_end",
            )
            .order_by(
                "car_id",
                "created"
            )
        )

        # =================================================
        # LOGBOOK MAP
        # =================================================
        logbook_map = defaultdict(list)

        for lb in logbooks:

            ym = lb["created"].strftime(
                "%Y-%m"
            )

            key = (
                lb["car_id"],
                ym
            )

            logbook_map[key].append(lb)

        # =================================================
        # GROUP RESULT
        # =================================================
        grouped_qty = defaultdict(float)

        grouped_km = defaultdict(float)

        meta_map = {}

        for row in oil_rows:

            item = row["item"]

            car_obj = row["car"]

            year = item["year"]

            month = item["month"]

            year_month = item["year_month"]

            # =============================================
            # GROUP KEY
            # =============================================
            key = (
                year_month,
                car_obj["id"],
                b_com.code,
                car_obj["car_dep_id"],
            )

            # =============================================
            # SUM LITER
            # =============================================
            grouped_qty[key] += float(
                item["sum_qty"] or 0
            )

            # =============================================
            # KM
            # =============================================
            entries = logbook_map.get(
                (
                    car_obj["id"],
                    year_month
                ),
                []
            )

            if entries:

                start_mile = (
                    entries[0]["mile_start"] or 0
                )

                end_mile = (
                    entries[-1]["mile_end"] or 0
                )

                diff_km = end_mile - start_mile

                if diff_km > 0:

                    grouped_km[key] += float(diff_km)

            # =============================================
            # META
            # =============================================
            meta_map[key] = {
                "year": year,

                "month": month,

                "month_th": THAI_MONTHS.get(month),

                "car_id": car_obj["id"],

                "branch_company": b_com.id,

                "car_dep": car_obj["car_dep_id"],
            }

        # =================================================
        # BUILD RESULT
        # =================================================
        for key in grouped_qty.keys():

            meta = meta_map[key]

            qty = grouped_qty[key]

            km = grouped_km[key]

            result.append({
                "year": meta["year"],

                "month": meta["month"],

                "month_th": meta["month_th"],

                "sum_liter": round(qty, 2),

                "sum_km": round(km, 2),

                "liter_per_km": round(
                    qty / km,
                    4
                ) if km else 0,

                "car_id": meta["car_id"],

                "branch_company": meta["branch_company"],

                "car_dep": meta["car_dep"],
            })

    # =====================================================
    # SORT
    # =====================================================
    result = sorted(
        result,
        key=lambda x: (
            x["year"],
            x["month"],
            x["branch_company"],
            x["car_dep"] if x["car_dep"] is not None else -1,
            x["car_id"],
        )
    )

    return Response(result)

def calByCarDep(car_dep):
    # 🔧 ปรับตามจริงของคุณ
    if str(car_dep) == "2":   # รถบรรทุก/ยานพาหนะ
        return 35
    elif str(car_dep) == "3": # เครื่องจักรกลหนัก
        return 10
    return 8


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def apiExpWorkByMonth(request, start_date, end_date, comp, car_dep):

    startDate = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
    endDate = datetime.datetime.strptime(end_date, "%Y-%m-%d").date()

    b_com = BaseBranchCompany.objects.get(code=comp)

    # 🔹 base queryset
    base_qs = CarLogbook.objects.filter(
        branch_company=b_com,
        created__gte=startDate,   # ✅ use parsed date objects, not raw strings
        created__lte=endDate,
        car__car_dep=car_dep,

    ).annotate(
        year=ExtractYear('created'),
        month=ExtractMonth('created'),
        year_month=Concat(
            Cast(ExtractYear('created'), models.CharField()),
            Value('-'),
            Cast(ExtractMonth('created'), models.CharField()),
            output_field=models.CharField()
        )
    )

    # 🔹 Subquery: mile_start (first record of month per car)
    first_mile = CarLogbook.objects.filter(
        car=OuterRef('car'),
        created__year=OuterRef('year'),
        created__month=OuterRef('month'),
    ).order_by('created').values('mile_start')[:1]

    # 🔹 Subquery: mile_end (last record of month per car)
    last_mile = CarLogbook.objects.filter(
        car=OuterRef('car'),
        created__year=OuterRef('year'),
        created__month=OuterRef('month'),
    ).order_by('-created').values('mile_end')[:1]

    # 🔥 STEP 1: fetch raw rows
    raw_list = list(
        base_qs
        .values('car', 'year', 'month', 'year_month')
        .annotate(
            mile_start=Subquery(first_mile),
            mile_end=Subquery(last_mile),
        )
        .annotate(
            diff_mile=F('mile_end') - F('mile_start')
        )
    )

    # ✅ deduplicate by (car, year_month) — keep only 1 row per car/month
    seen = {}
    for row in raw_list:
        key = (row['car'], row['year_month'])
        if key not in seen:
            seen[key] = row

    per_car_list = list(seen.values())

    # 🔥 STEP 2: count distinct days PER CAR per month in Python
    # query: distinct dates per (car, year_month)
    day_per_car_qs = list(
        base_qs
        .values('car', 'year_month')
        .annotate(
            count_days=Count('created', distinct=True)
        )
    )

    # dict: (car, year_month) -> count_days
    day_per_car_map = {
        (d['car'], d['year_month']): d['count_days']
        for d in day_per_car_qs
    }

    # 🔥 STEP 3: sum diff_mile and count_days per year_month in Python
    monthly_map = {}  # year_month -> { sum_diff_mile, count_diff_time }

    for row in per_car_list:
        ym = row['year_month']
        car = row['car']
        diff = row['diff_mile'] or 0
        days = day_per_car_map.get((car, ym), 0)

        # 🔒 cap each car at 31 days per business rule
        if days > 31:
            days = 31

        if ym not in monthly_map:
            monthly_map[ym] = {'sum_diff_mile': 0, 'count_diff_time': 0}

        monthly_map[ym]['sum_diff_mile'] += diff
        monthly_map[ym]['count_diff_time'] += days

    # 🔥 STEP 4: build result
    result = []

    for ym in sorted(monthly_map.keys()):
        diff_mile = monthly_map[ym]['sum_diff_mile']
        count = monthly_map[ym]['count_diff_time']

        percent = round(
            (diff_mile / (count * calByCarDep(car_dep))) * 100,
            2
        ) if count else 0

        result.append({
            'year_month': ym,
            'sum_diff_mile': diff_mile,
            'count_diff_time': count,
            'percent': percent,
        })

    return Response(result)

###############################################################################
############ ดึงชั่วโมงการทำงานของรถ ตาม car_dep และ company ทั้งหมด ##############
##############################################################################
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def getapiExpWorkByMonthAll(request, start_date, end_date):

    startDate = datetime.datetime.strptime(
        start_date,
        "%Y-%m-%d"
    ).date()

    endDate = datetime.datetime.strptime(
        end_date,
        "%Y-%m-%d"
    ).date()

    # 🔹 base queryset
    base_qs = (
        CarLogbook.objects
        .filter(
            created__gte=startDate,
            created__lte=endDate,
        )
        .annotate(
            year=ExtractYear('created'),
            month=ExtractMonth('created'),
            year_month=Concat(
                Cast(
                    ExtractYear('created'),
                    models.CharField()
                ),
                Value('-'),
                Cast(
                    ExtractMonth('created'),
                    models.CharField()
                ),
                output_field=models.CharField()
            )
        )
    )

    # 🔹 first mile per car/month
    first_mile = (
        CarLogbook.objects
        .filter(
            car=OuterRef('car'),
            created__year=OuterRef('year'),
            created__month=OuterRef('month'),
        )
        .order_by('created')
        .values('mile_start')[:1]
    )

    # 🔹 last mile per car/month
    last_mile = (
        CarLogbook.objects
        .filter(
            car=OuterRef('car'),
            created__year=OuterRef('year'),
            created__month=OuterRef('month'),
        )
        .order_by('-created')
        .values('mile_end')[:1]
    )

    # 🔥 STEP 1
    raw_list = list(
        base_qs
        .values(
            'car',
            'branch_company_id',
            'car__car_dep_id',
            'year',
            'month',
            'year_month',
        )
        .annotate(
            mile_start=Subquery(first_mile),
            mile_end=Subquery(last_mile),
        )
        .annotate(
            diff_mile=F('mile_end') - F('mile_start')
        )
    )

    # 🔥 remove duplicate per car/month
    seen = {}

    for row in raw_list:

        key = (
            row['car'],
            row['year'],
            row['month'],
            row['branch_company_id'],
            row['car__car_dep_id'],
        )

        if key not in seen:
            seen[key] = row

    per_car_list = list(seen.values())

    # 🔥 STEP 2
    day_per_car_qs = list(
        base_qs
        .values(
            'car',
            'year_month',
        )
        .annotate(
            count_days=Count(
                'created',
                distinct=True
            )
        )
    )

    # 🔹 map
    day_per_car_map = {
        (
            item['car'],
            item['year_month']
        ): item['count_days']
        for item in day_per_car_qs
    }

    # ชั่วโมงหน้าปัดคิดทีละรายการ (ทนเลขที่กรอกผิดหลักทศนิยม ดู stock/meter_hours.py)
    meter_hours_map = meter_hours_by_car_month(base_qs)

    # 🔥 STEP 3
    monthly_map = defaultdict(lambda: {
        'sum_diff_mile': 0,
        'count_diff_time': 0,
        'meter_hours': 0,
    })

    for row in per_car_list:

        ym = row['year_month']

        car = row['car']

        branch_company = row['branch_company_id']

        car_dep = row['car__car_dep_id']

        # ✅ include car in group key
        key = (
            ym,
            branch_company,
            car_dep,
            car,
        )

        diff = row['diff_mile'] or 0

        days = day_per_car_map.get(
            (car, ym),
            0
        )

        # 🔒 max 31 days
        if days > 31:
            days = 31

        monthly_map[key]['sum_diff_mile'] += diff
        monthly_map[key]['count_diff_time'] += days
        monthly_map[key]['meter_hours'] = meter_hours_map.get((car, ym), 0)

    # 🔥 STEP 4
    result = []

    # รถบางคันไม่มีแผนก (car_dep = None) -> เทียบ None กับตัวเลขไม่ได้ ให้ None ไปอยู่ท้ายแทน
    def none_last(key):
        return tuple((value is None, value or 0) for value in key)

    for key in sorted(monthly_map.keys(), key=none_last):

        ym, branch_company, car_dep, car_id = key

        year, month = ym.split('-')

        month = month.zfill(2)

        diff_mile = monthly_map[key]['sum_diff_mile']

        count = monthly_map[key]['count_diff_time']

        percent = round(
            (
                diff_mile /
                (
                    count *
                    calByCarDep(car_dep)
                )
            ) * 100,
            2
        ) if count else 0

        result.append({
            "month": month,
            "month_th": THAI_MONTHS.get(month, ""),
            "year": str(year),

            "sum_diff_mile": float(diff_mile),

            "count_diff_time": int(count),

            # ชั่วโมงหน้าปัดรวมรายวัน (เครื่องจักร) แทน sum_diff_mile ที่เป็นเลขท้าย-ต้นเดือน
            "meter_hours": float(round(monthly_map[key]['meter_hours'], 2)),

            "percent": float(percent),

            "car_id": car_id,

            "branch_company": branch_company,

            "car_dep": car_dep,
        })

    return Response(result)


# ตัวเลือก "ภาค" ของตารางผู้จัดจำหน่ายอื่นๆ: เลือกแล้วใช้พิกัดเมืองหลักของภาคแทนตำแหน่งปัจจุบัน (ค้นตามรัศมีรอบจุดนี้)
REGION_PRESETS = [
    {"value": "central", "label": "ภาคกลาง", "city": "กรุงเทพมหานคร", "lat": "13.756331", "lng": "100.501765"},
    {"value": "north", "label": "ภาคเหนือ", "city": "เชียงใหม่", "lat": "18.788344", "lng": "98.985300"},
    {"value": "northeast", "label": "ภาคอีสาน", "city": "ขอนแก่น", "lat": "16.432200", "lng": "102.823600"},
    {"value": "south", "label": "ภาคใต้", "city": "สุราษฎร์ธานี", "lat": "9.138200", "lng": "99.321700"},
]


DISTRIBUTOR_TAB = 'Distributor'                   # แท็บการใช้งานใน UserProfile: เห็นเมนูผู้จัดจำหน่าย (ยกเว้นหน้าอนุมัติ)
APPROVE_DISTRIBUTOR_GROUP = 'ApproveDistributor'  # กลุ่มผู้ใช้: เห็นครบ + อนุมัติ


def is_approve_distributor(user):
    return user.groups.filter(name=APPROVE_DISTRIBUTOR_GROUP).exists()


def can_use_distributor_menu(user):
    """เมนู "ผู้จัดจำหน่าย": ติ๊กแท็บ Distributor ใน UserProfile หรืออยู่กลุ่ม ApproveDistributor (กำหนดในหน้า admin)"""
    if not user.is_authenticated:
        return False
    return is_approve_distributor(user) or BaseVisible.objects.filter(userprofile__user=user, name=DISTRIBUTOR_TAB).exists()


def _deny_distributor_menu(request):
    request = getattr(request, "_request", request)  # venderReport เป็น DRF view
    messages.error(request, f"คุณไม่มีสิทธิ์เข้าหน้านี้ (ต้องเปิดแท็บการใช้งาน {DISTRIBUTOR_TAB} หรืออยู่กลุ่ม {APPROVE_DISTRIBUTOR_GROUP})")
    return redirect("home")


def _distributor_member_only(view):
    """หน้าในเมนู "ผู้จัดจำหน่าย" (ยกเว้นหน้าอนุมัติ ซึ่งใช้ _approver_only)"""
    from functools import wraps

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not can_use_distributor_menu(request.user):
            return _deny_distributor_menu(request)
        return view(request, *args, **kwargs)
    return wrapper


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def venderReport(request, pages=None):
    if not can_use_distributor_menu(request.user):
        return _deny_distributor_menu(request)
    # ใหม่ -> เก่า: ร้านที่ import จาก Express มีวันที่สร้างเดียวกันหมด (16/02/2024) จึงเรียงต่อด้วยรหัส
    vender = Distributor.objects.select_related('type', 'genre').order_by('-created', '-id')

    # เพิ่มส่วนของการฟิลเตอร์ (ต้องทำก่อนตัดแบ่งหน้า)
    from stock.filters import DistributorFilter
    myFilter = DistributorFilter(request.GET, queryset=vender)
    vender = myFilter.qs

    # เลขหน้ามาจาก URL /report/vendor/<pages> เกินหน้าสุดท้ายจะพาไปหน้าสุดท้าย
    vender = Paginator(vender, 20).get_page(pages)
    vendor_page_range = vender.paginator.get_elided_page_range(vender.number, on_each_side=2, on_ends=1)
    vendor_total = vender.paginator.count

    content = {
        "vender":vender,
        "filter": myFilter,
        "vendor_page_range": vendor_page_range,
        "vendor_total": vendor_total,
        "vendor_query": request.GET.urlencode(),
        **_vendor_menu("in"),
    }
    print(content)
    # ใช้ content['vender'] แทน content.vender เพราะเป็น Dictionary
    print(content['vender'])
    return render(request, "report/viewVendor.html" , content )


def _vendor_menu(active):
    """ไฮไลต์เมนูย่อยของ "ผู้จัดจำหน่าย" ใน sidebar (in / ext / cand / ap) และกางเมนูค้างไว้"""
    return {f"vd_{active}_page": "tab-active", "vd_show": "show"}


@login_required(login_url='signIn')
@_distributor_member_only
def externalVendorReport(request):
    """หน้าค้นหาผู้จัดจำหน่ายอื่นๆ จากแผนที่ (TomTom / OpenStreetMap) + เสนอเพิ่มเป็น Supplier"""
    ext = _external_vendor_data(request)
    external_vendors = ext["vendors"]
    external_total = len(external_vendors)
    external_page = Paginator(external_vendors, 20).get_page(request.GET.get("ext_page"))
    external_page_range = external_page.paginator.get_elided_page_range(external_page.number, on_each_side=2, on_ends=1)

    # query string เดิมทั้งหมด (lat/lng/keyword/ฟิลเตอร์) ยกเว้น ext_page ไว้ต่อท้ายลิงก์เปลี่ยนหน้า / export
    ext_query = request.GET.copy()
    ext_query.pop("ext_page", None)
    ext_query = ext_query.urlencode()

    # dropdown "ค้นหารอบ" ช่องเดียว (param place): o<pk> = ไซต์บริษัท (เพิ่ม/ลบในหน้า admin), r<ภาค> = เมืองหลักของภาค,
    # current = ตำแหน่งปัจจุบัน, manual = กรอกพิกัดเอง
    origin_presets = list(BaseVendorOrigin.objects.filter(is_active=True))
    place = request.GET.get("place") or ""
    origin = next((o for o in origin_presets if place == f"o{o.pk}"), None)
    region = next((r for r in REGION_PRESETS if place == f"r{r['value']}"), None)
    if not (origin or region or place in ("current", "manual")):
        place = "manual" if ext["lat"] and ext["lng"] else ""

    return render(request, "report/viewExternalVendor.html", {
        "origin_presets": origin_presets,
        "origin": origin,
        "region": region,
        "place": place,
        "external_vendors": external_page,
        "external_page_range": external_page_range,
        "ext_query": ext_query,
        "lat": ext["lat"],
        "lng": ext["lng"],
        "keyword": ext["keyword"],
        "radius_km": ext["radius_km"],
        "external_total": external_total,
        "shop_type": ext["shop_type"],
        "shop_type_options": ext["shop_type_options"],
        "category": ext["category"],
        "category_options": ext["category_options"],
        "source": ext["source"],
        "tomtom_available": bool(settings.TOMTOM_API_KEY),
        "region_presets": REGION_PRESETS,
        "system_status": ext["system_status"],
        "system_status_options": ext["system_status_options"],
        **_vendor_menu("ext"),
    })


@login_required(login_url='signIn')
@_distributor_member_only
def distributorCandidateList(request):
    """หน้าใบขอเพิ่ม Supplier ทั้งหมด (อ่านจาก DB) แยกแท็บตามสถานะ"""
    context = _candidate_section(request)
    context.update(_vendor_menu("cand"))
    return render(request, "report/distributorCandidateList.html", context)


# แท็บของการ์ด "ใบขอเพิ่ม Supplier" ในหน้ารายงาน: (ค่า, ชื่อ, สถานะที่รวมไว้)
CANDIDATE_TABS = [
    ("open", "ร่าง / รออนุมัติ", ("draft", "submitted")),
    ("submitted", "รออนุมัติ", ("submitted",)),
    ("draft", "ร่าง", ("draft",)),
    ("approved", "อนุมัติแล้ว", ("approved",)),
    ("rejected", "ไม่อนุมัติ", ("rejected",)),
]


def _candidate_section(request):
    """ใบขอเพิ่ม Supplier ที่เก็บไว้ใน DB แสดงในหน้ารายงานทันที ไม่ต้องค้นจากแผนที่ (API) ก่อน"""
    tabs = {value: statuses for value, _, statuses in CANDIDATE_TABS}
    cand_status = request.GET.get("cand_status")
    if cand_status not in tabs:
        cand_status = "open"
    counts = dict(DistributorCandidate.objects.values_list("status").annotate(c=Count("id")))
    candidates = (
        DistributorCandidate.objects.filter(status__in=tabs[cand_status])
        .select_related("requested_by", "approved_by", "distributor")
        .order_by("-submitted_at", "-created")
    )
    page = Paginator(candidates, 10).get_page(request.GET.get("cand_page"))

    # query string เดิมทั้งหมด (ตัวกรองตารางอื่น / lat lng) ยกเว้นของการ์ดนี้ ไว้ต่อท้ายลิงก์แท็บ / เปลี่ยนหน้า
    cand_query = request.GET.copy()
    cand_query.pop("cand_status", None)
    cand_query.pop("cand_page", None)
    return {
        "candidates": page,
        "cand_status": cand_status,
        "cand_tabs": [
            {"value": value, "label": label, "count": sum(counts.get(s, 0) for s in statuses)}
            for value, label, statuses in CANDIDATE_TABS
        ],
        "cand_query": cand_query.urlencode(),
    }


def _external_vendor_data(request):
    """อ่านตัวกรองของตารางผู้จัดจำหน่ายอื่นๆ จาก query string แล้วคืนรายการร้านที่กรองแล้ว (ใช้ทั้งหน้า report และ export)"""
    # lat/lng มาจาก GPS ของเครื่อง user หรือที่ user กรอกเอง (ส่งมาทาง query string)
    lat = request.GET.get("lat")
    lng = request.GET.get("lng")
    keyword = request.GET.get("keyword")
    try:
        lat_f, lng_f = float(lat), float(lng)
        if not (-90 <= lat_f <= 90 and -180 <= lng_f <= 180):
            raise ValueError
    except (TypeError, ValueError):
        lat = lng = None

    try:
        radius_km = min(max(int(request.GET.get("radius", 10)), 1), 50)
    except ValueError:
        radius_km = 10

    # แหล่งข้อมูล: tomtom (ค่าเริ่มต้นเมื่อมี API key) / osm
    source = request.GET.get("source")
    if source not in ("tomtom", "osm"):
        source = "tomtom" if settings.TOMTOM_API_KEY else "osm"

    external_vendors = []
    if lat and lng:
        if source == "tomtom":
            # ไม่มี keyword: ดึงเฉพาะหมวดของฝ่ายซื้อ (1 หมวด = 1 request, cache 1 ชม.)
            external_vendors = fetch_vendors_from_tomtom(
                lat_f, lng_f, radius=radius_km * 1000, keyword=keyword,
                category_ids=None if keyword else list(TOMTOM_CATEGORIES),
            )
        else:
            external_vendors = fetch_vendors_from_openstreetmap(lat_f, lng_f, radius=radius_km * 1000, keyword=keyword)

    from collections import Counter
    for ev in external_vendors:
        if source == "tomtom":
            tt_category, tt_label = TOMTOM_CATEGORIES.get(ev["category_id"], ("other", None))
            ev["category"] = tt_category
            ev["shop_type_label"] = tt_label or ev["shop_type"] or "ไม่ระบุ"
        else:
            ev["category"] = purchasing_category(ev["shop_type"])
            ev["shop_type_label"] = osm_shop_type_label(ev["shop_type"])
        ev["category_label"] = PURCHASING_CATEGORY_LABELS[ev["category"]]
    shop_type_labels = {ev["shop_type"] or "": ev["shop_type_label"] for ev in external_vendors}

    # หมวดฝ่ายซื้อ: นับจากผลทั้งหมด / "purchasing" = รวมทั้ง 3 หมวด
    category_counts = Counter(ev["category"] for ev in external_vendors)
    category_options = [
        {"value": "purchasing", "label": "ทั้ง 3 หมวดของฝ่ายซื้อ", "count": sum(category_counts[k] for k, _, _ in PURCHASING_CATEGORIES)},
    ] + [
        {"value": key, "label": PURCHASING_CATEGORY_LABELS[key], "count": category_counts[key]}
        for key in [k for k, _, _ in PURCHASING_CATEGORIES] + ["other"]
    ]

    category = request.GET.get("category")
    if category == "purchasing":
        external_vendors = [ev for ev in external_vendors if ev["category"] != "other"]
    elif category in PURCHASING_CATEGORY_LABELS:
        external_vendors = [ev for ev in external_vendors if ev["category"] == category]
    else:
        category = None

    # ตัวเลือกประเภทร้าน นับจากผลหลังกรองหมวด แต่ก่อนกรองประเภท จะได้สลับประเภทได้ตลอด
    shop_type_counts = Counter(ev["shop_type"] or "" for ev in external_vendors)
    shop_type_options = [
        {"value": t, "label": shop_type_labels[t], "count": c}
        for t, c in shop_type_counts.most_common()
    ]

    shop_type = request.GET.get("shop_type")
    if shop_type is not None and shop_type in shop_type_counts:
        external_vendors = [ev for ev in external_vendors if (ev["shop_type"] or "") == shop_type]
    else:
        shop_type = None

    # สถานะในระบบ: เทียบ place_id กับ Distributor ที่อนุมัติแล้ว และร้านที่เสนอไว้ใน DistributorCandidate
    _annotate_system_status(external_vendors, source)
    system_status_counts = Counter(ev["system_status"] for ev in external_vendors)
    system_status_options = [
        {"value": key, "label": label, "count": system_status_counts[key]}
        for key, label in SYSTEM_STATUS_LABELS.items()
    ]

    system_status = request.GET.get("system_status")
    if system_status in SYSTEM_STATUS_LABELS:
        external_vendors = [ev for ev in external_vendors if ev["system_status"] == system_status]
    else:
        system_status = None

    return {
        "vendors": external_vendors,
        "lat": lat,
        "lng": lng,
        "keyword": keyword,
        "radius_km": radius_km,
        "source": source,
        "category": category,
        "category_options": category_options,
        "shop_type": shop_type,
        "shop_type_options": shop_type_options,
        "system_status": system_status,
        "system_status_options": system_status_options,
    }


SYSTEM_STATUS_LABELS = {
    "new": "ยังไม่มีในระบบ",
    "draft": "กำลังกรอกฟอร์ม",
    "pending": "รออนุมัติ",
    "in_system": "มีในระบบแล้ว",
    "rejected": "ไม่อนุมัติ",
}

# สถานะของใบขอเพิ่ม -> สถานะที่แสดงในตารางผู้จัดจำหน่ายอื่นๆ
CANDIDATE_SYSTEM_STATUS = {
    DistributorCandidate.STATUS_DRAFT: "draft",
    DistributorCandidate.STATUS_SUBMITTED: "pending",
    DistributorCandidate.STATUS_REJECTED: "rejected",
}

# ส่วนหัวของใบ FM-PU-005 ที่ผู้คัดเลือกกรอกได้
CANDIDATE_HEADER_FIELDS = ("name", "address", "branch", "contact", "tel", "fax", "other_contact", "tax_id", "email")


def external_place_id(ev, source):
    """รหัสร้านจากแผนที่ที่ใช้เก็บใน Distributor.place_id / OSM ใส่ชนิดนำหน้า เพราะ node กับ way ใช้เลขซ้ำกันได้"""
    if source == "tomtom":
        return ev.get("tomtom_id")
    if ev.get("osm_id") is None:
        return None
    return f"{ev.get('osm_type') or 'node'}/{ev['osm_id']}"


def _annotate_system_status(external_vendors, source):
    """เติม place_id / system_status / distributor_id / candidate_id ให้ร้านจากแผนที่แต่ละร้าน (query 2 ครั้งต่อหน้า)"""
    for ev in external_vendors:
        ev["place_source"] = source
        ev["place_id"] = external_place_id(ev, source)
    place_ids = [ev["place_id"] for ev in external_vendors if ev["place_id"]]

    in_system = dict(
        Distributor.objects.filter(place_source=source, place_id__in=place_ids).values_list("place_id", "id")
    )
    candidates = {
        place_id: (pk, status)
        for place_id, pk, status in DistributorCandidate.objects.filter(
            place_source=source, place_id__in=place_ids
        ).values_list("place_id", "pk", "status")
    }
    for ev in external_vendors:
        pid = ev["place_id"]
        candidate_pk, candidate_status = candidates.get(pid, (None, None))
        ev["distributor_id"] = in_system.get(pid)
        ev["candidate_id"] = candidate_pk
        if ev["distributor_id"]:
            ev["system_status"] = "in_system"
        else:
            ev["system_status"] = CANDIDATE_SYSTEM_STATUS.get(candidate_status, "new")
        ev["system_status_label"] = SYSTEM_STATUS_LABELS[ev["system_status"]]



def _redirect_back(request, fallback="viewExternalVendorReport"):
    """กลับไปหน้าเดิม (พร้อมตัวกรองเดิม) ถ้า next เป็น URL ภายในเว็บเรา"""
    from django.utils.http import url_has_allowed_host_and_scheme
    next_url = request.POST.get("next")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return redirect(next_url)
    return redirect(fallback)


def _parse_coordinate(value, limit):
    try:
        d = Decimal(str(value)).quantize(Decimal("0.000001"))
    except (InvalidOperation, TypeError, ValueError):
        return None
    return d if -limit <= d <= limit else None


@login_required(login_url='signIn')
@_distributor_member_only
@require_http_methods(["POST"])
def proposeDistributorCandidate(request):
    """ผู้ใช้กด "เสนอเพิ่ม" จากตารางผู้จัดจำหน่ายอื่นๆ -> สร้างใบขอเพิ่ม (ร่าง) จากข้อมูลแผนที่ แล้วไปหน้ากรอกฟอร์ม"""
    source = request.POST.get("place_source")
    place_id = (request.POST.get("place_id") or "").strip()
    name = (request.POST.get("name") or "").strip()
    if source not in ("tomtom", "osm") or not place_id or not name:
        messages.error(request, "ข้อมูลร้านไม่ครบ เสนอเพิ่มไม่สำเร็จ")
        return _redirect_back(request)

    existing = Distributor.objects.filter(place_source=source, place_id=place_id).first()
    if existing:
        messages.info(request, f"ร้าน {name} มีในระบบแล้ว (รหัส {existing.id})")
        return _redirect_back(request)

    candidate = DistributorCandidate.objects.filter(place_source=source, place_id=place_id).first()
    if candidate and candidate.status == DistributorCandidate.STATUS_SUBMITTED:
        messages.info(request, f"ร้าน {name} ส่งฟอร์มแล้ว อยู่ระหว่างรออนุมัติ")
        return redirect("distributorCandidateDetail", candidate.pk)
    if candidate and candidate.status == DistributorCandidate.STATUS_DRAFT:
        if candidate.requested_by_id != request.user.id:
            messages.info(request, f"ร้าน {name} มีผู้คัดเลือกคนอื่นกำลังกรอกฟอร์มอยู่")
            return redirect("distributorCandidateDetail", candidate.pk)
        return redirect("distributorCandidateForm", candidate.pk)

    if candidate is None:
        candidate = DistributorCandidate(
            place_source=source,
            place_id=place_id,
            name=name[:255],
            address=(request.POST.get("address") or "").strip() or None,
            tel=(request.POST.get("tel") or "").strip()[:255] or None,
            shop_type=(request.POST.get("shop_type") or "").strip()[:255] or None,
            latitude=_parse_coordinate(request.POST.get("lat"), 90),
            longitude=_parse_coordinate(request.POST.get("lng"), 180),
        )
    # ใบที่เคยไม่อนุมัติ (หรือร้านที่เคยอนุมัติแต่ Distributor ถูกลบ) เปิดเป็นร่างใหม่ คำตอบเดิมยังอยู่ให้แก้ต่อ
    _reopen_candidate(candidate, request.user)
    return redirect("distributorCandidateForm", candidate.pk)


def _reopen_candidate(candidate, user):
    """เปิดใบเป็นร่างอีกครั้ง: คำตอบเดิมยังอยู่ / เก็บเหตุผลที่ไม่อนุมัติครั้งก่อนไว้แสดงบนฟอร์มตอนแก้"""
    candidate.status = DistributorCandidate.STATUS_DRAFT
    candidate.requested_by = user
    candidate.created = timezone.now()
    candidate.submitted_at = None
    candidate.approved_by = None
    candidate.approved_at = None
    candidate.distributor = None
    candidate.save()


@login_required(login_url='signIn')
@_distributor_member_only
@require_http_methods(["POST"])
def distributorCandidateReopen(request, pk):
    """ปุ่ม "เสนอใหม่" ในแท็บไม่อนุมัติของหน้า /report/vendor/candidate/ (ไม่ต้องไปหาร้านในแผนที่)"""
    candidate = get_object_or_404(DistributorCandidate, pk=pk)
    if candidate.status != DistributorCandidate.STATUS_REJECTED:
        messages.warning(request, f"ใบของร้าน {candidate.name} ไม่ได้อยู่ในสถานะไม่อนุมัติ")
        return redirect(reverse("distributorCandidateList") + "?cand_status=rejected")
    existing = Distributor.objects.filter(place_source=candidate.place_source, place_id=candidate.place_id).first()
    if existing:
        messages.info(request, f"ร้าน {candidate.name} มีในระบบแล้ว (รหัส {existing.id})")
        return redirect(reverse("distributorCandidateList") + "?cand_status=rejected")
    _reopen_candidate(candidate, request.user)
    messages.success(request, f"เปิดใบของร้าน {candidate.name} เป็นร่างแล้ว แก้ไขแล้วกดส่งฟอร์มอีกครั้ง")
    return redirect("distributorCandidateForm", candidate.pk)


def _can_edit_candidate(user, candidate):
    return candidate.status == DistributorCandidate.STATUS_DRAFT and (
        candidate.requested_by_id == user.id or user.is_superuser
    )


@login_required(login_url='signIn')
@_distributor_member_only
@require_http_methods(["POST"])
def distributorCandidateCheck(request, pk=None):
    """ปุ่ม "ตรวจเกณฑ์" ในหน้ากรอกฟอร์ม: ตรวจคำตอบที่เลือกอยู่บนหน้าจอ โดยไม่บันทึก (pk=None = ร้านที่กรอกเอง ยังไม่บันทึก)"""
    if pk is None:
        candidate = DistributorCandidate(place_source=PLACE_SOURCE_MANUAL, requested_by=request.user)
    else:
        candidate = get_object_or_404(DistributorCandidate, pk=pk)
        if not _can_edit_candidate(request.user, candidate):
            return JsonResponse({"error": "ใบนี้แก้ไขไม่ได้"}, status=403)

    evaluation = candidate.evaluate(answers=_posted_answers(request, candidate))
    return JsonResponse({
        "html": render_to_string("report/_distributorCandidateSummary.html", {"evaluation": evaluation}, request=request),
        "missing": [r.pk for r in evaluation["missing"]],
        "passed": not evaluation["missing"] and evaluation["mandatory_passed"],
    })


@login_required(login_url='signIn')
@_distributor_member_only
def distributorCandidateForm(request, pk):
    """ผู้คัดเลือกกรอกใบขอเพิ่ม Supplier: ส่วนหัว + ผ่าน/ไม่ผ่าน ทีละหลักเกณฑ์ -> บันทึกร่าง / ส่งฟอร์ม"""
    candidate = get_object_or_404(DistributorCandidate, pk=pk)
    if not _can_edit_candidate(request.user, candidate):
        messages.warning(request, "ใบนี้แก้ไขไม่ได้ (ส่งฟอร์มแล้ว หรือคุณไม่ใช่ผู้คัดเลือกของใบนี้)")
        return redirect("distributorCandidateDetail", pk)

    if request.method == "POST":
        if request.POST.get("action") == "cancel":
            name = candidate.name
            candidate.delete()
            messages.success(request, f"ยกเลิกใบขอเพิ่มร้าน {name} แล้ว")
            return redirect("distributorCandidateList")

        _apply_candidate_header(request, candidate)
        return _save_candidate_form(request, candidate)

    return _render_candidate_form(request, candidate, candidate.evaluate())


@login_required(login_url='signIn')
@_distributor_member_only
def distributorCandidateNew(request):
    """เพิ่มร้านเอง (ไม่เจอในแผนที่): ฟอร์มเดียวกับใบที่เสนอจากแผนที่ บันทึกลง DB ตอนกดบันทึกร่าง / ส่งฟอร์ม เท่านั้น"""
    candidate = DistributorCandidate(
        place_source=PLACE_SOURCE_MANUAL, requested_by=request.user, status=DistributorCandidate.STATUS_DRAFT, name="",
    )
    if request.method == "POST":
        if request.POST.get("action") == "cancel":
            messages.info(request, "ยกเลิกการเพิ่มร้านแล้ว")
            return redirect("distributorCandidateList")

        _apply_candidate_header(request, candidate)
        if not candidate.name:
            messages.error(request, "กรุณากรอกชื่อบริษัท/ร้านค้า")
            return _render_candidate_form(request, candidate, candidate.evaluate(answers=_posted_answers(request, candidate)))

        import uuid
        candidate.place_id = f"{PLACE_SOURCE_MANUAL}-{uuid.uuid4().hex}"
        candidate.created = timezone.now()
        response = _save_candidate_form(request, candidate)
        similar = _similar_vendor_names(candidate.name, exclude_candidate_pk=candidate.pk)
        if similar:
            messages.warning(request, "มีร้านชื่อใกล้เคียงอยู่แล้ว ตรวจสอบว่าไม่ใช่ร้านเดียวกัน: " + ", ".join(similar))
        return response

    return _render_candidate_form(request, candidate, candidate.evaluate(answers={}))


def _apply_candidate_header(request, candidate):
    """ส่วนหัวของใบขอเพิ่ม (ข้อมูลผู้ขาย) จากฟอร์ม -> candidate (ยังไม่ save)"""
    for field in CANDIDATE_HEADER_FIELDS:
        value = (request.POST.get(field) or "").strip()
        setattr(candidate, field, value or (candidate.name if field == "name" else None))
    candidate.name = name_with_branch(candidate.name, candidate.branch)
    # dropdown คำนำหน้า / เครดิต / ชนิดภาษี / ชนิด / ประเภท (รหัสของ Express) ค่าที่ไม่มีในตารางถือว่าไม่เลือก
    candidate.prefix = BasePrefix.objects.filter(pk=request.POST.get("prefix") or None).first()
    candidate.credit = BaseCredit.objects.filter(pk=request.POST.get("credit") or None).first()
    candidate.vat_type = BaseVatType.objects.filter(pk=request.POST.get("vat_type") or None).first()
    candidate.type = BaseDistributorType.objects.filter(pk=request.POST.get("type") or None).first()
    candidate.genre = BaseDistributorGenre.objects.filter(pk=request.POST.get("genre") or None).first()


# ชื่อที่ระบบต่อสาขาไว้เอง: "... (สาขา 2)" / "... (สำนักงานใหญ่)" (วงเล็บอื่นในชื่อร้านไม่แตะ)
_BRANCH_SUFFIX = re.compile(r"\((?:สาขา[^()]*|สำนักงานใหญ่)\)$")


def name_with_branch(name, branch):
    """ชื่อบริษัท + สาขา แบบ "ชื่อบริษัท (สาขา x)" ตัดสาขาที่เคยต่อไว้ออกก่อน ไม่งั้นบันทึกซ้ำจะต่อซ้อน"""
    max_len = DistributorCandidate._meta.get_field("name").max_length
    # ตัดความยาวก่อนเข้า regex (POST ส่งมายาวเท่าไหร่ก็ได้) และไม่ขึ้นต้น pattern ด้วย \s* กัน backtrack แบบ O(n^2)
    base = _BRANCH_SUFFIX.sub("", (name or "").strip()[:max_len]).rstrip()
    branch = (branch or "").strip()[:max_len]
    if not branch or not base:
        return base
    suffix = f" ({branch})" if branch.startswith("สาขา") or branch == "สำนักงานใหญ่" else f" (สาขา {branch})"
    return (base[: max(max_len - len(suffix), 0)].rstrip() + suffix)[:max_len]


def _posted_answers(request, candidate):
    """คำตอบ ผ่าน/ไม่ผ่าน ที่เลือกบนหน้าจอ (ยังไม่บันทึก) -> {rule_id: DistributorForm}"""
    answers = {}
    for key, value in request.POST.items():
        if key.startswith("ans_") and key[4:].isdigit() and value in (DistributorForm.ANS_PASS, DistributorForm.ANS_FAIL):
            rule_id = int(key[4:])
            answers[rule_id] = DistributorForm(
                candidate=candidate, question_id=rule_id, ans=value,
                remark=(request.POST.get(f"remark_{rule_id}") or "").strip() or None,
            )
    return answers


def _save_candidate_form(request, candidate):
    """บันทึกใบขอเพิ่ม + คำตอบรายข้อ แล้วบันทึกร่าง / ส่งฟอร์ม ตามปุ่มที่กด"""
    action = request.POST.get("action")
    candidate.save()

    # ตอบได้เฉพาะข้อที่ไม่มีข้อย่อย ข้อหลักคำนวณผลจากข้อย่อย
    for row in candidate.evaluate()["rows"]:
        if not row["is_leaf"]:
            continue
        rule = row["rule"]
        ans = request.POST.get(f"ans_{rule.pk}")
        remark = (request.POST.get(f"remark_{rule.pk}") or "").strip() or None
        if ans in (DistributorForm.ANS_PASS, DistributorForm.ANS_FAIL):
            DistributorForm.objects.update_or_create(
                candidate=candidate, question=rule, defaults={"ans": ans, "remark": remark},
            )
        else:
            DistributorForm.objects.filter(candidate=candidate, question=rule).delete()

    if action == "submit":
        evaluation = candidate.evaluate()
        if evaluation["missing"]:
            codes = ", ".join(r.code for r in evaluation["missing"])
            messages.error(request, f"ยังส่งฟอร์มไม่ได้ กรุณาตอบหลักเกณฑ์ให้ครบ (ข้อ {codes})")
            return redirect("distributorCandidateForm", candidate.pk)
        # ผู้อนุมัติไม่ได้เลือกชนิดภาษีแล้ว ใช้ค่าจากใบ (Distributor.vat_type_id ใน DB จริงเป็น NOT NULL)
        if candidate.vat_type_id is None:
            messages.error(request, "ยังส่งฟอร์มไม่ได้ กรุณาเลือกชนิดภาษี")
            return redirect("distributorCandidateForm", candidate.pk)
        candidate.status = DistributorCandidate.STATUS_SUBMITTED
        candidate.submitted_at = timezone.now()
        candidate.save()
        messages.success(request, f"ส่งใบขอเพิ่มร้าน {candidate.name} แล้ว รอผู้อนุมัติ")
        return redirect("distributorCandidateDetail", candidate.pk)

    messages.success(request, "บันทึกร่างแล้ว")
    return redirect("distributorCandidateForm", candidate.pk)


def _render_candidate_form(request, candidate, evaluation):
    return render(request, "report/distributorCandidateForm.html", {
        "candidate": candidate,
        "evaluation": evaluation,
        "ans_choices": DistributorForm.ANS_CHOICES,
        "prefix_options": BasePrefix.objects.order_by("id"),
        "credit_options": _credit_options(),
        "vat_type_options": BaseVatType.objects.order_by("id"),
        "type_options": BaseDistributorType.objects.order_by("id"),
        "genre_options": BaseDistributorGenre.objects.order_by("id"),
        **_vendor_menu("cand"),
    })


def _credit_options():
    """BaseCredit เรียงตามจำนวนวัน ("0 วัน", "7 วัน", ...) ค่าที่ไม่ใช่ตัวเลข เช่น "เข้าลิสซิ่ง" อยู่ท้าย"""
    def days(credit):
        m = re.match(r"\s*(\d+)", credit.name or "")
        return (0, int(m.group(1))) if m else (1, credit.name or "")
    return sorted(BaseCredit.objects.all(), key=days)


# คำนำหน้า/ต่อท้ายนิติบุคคล + เครื่องหมาย ที่ตัดออกก่อนเทียบชื่อร้าน
# "co., ltd": ห้ามเขียน \s*,?\s* (\s* สองตัวติดกัน backtrack แบบ O(n^2) กับช่องว่างยาวๆ) ใช้ (?:,\s*)? แทน
_VENDOR_NAME_NOISE = re.compile(
    r"ห้างหุ้นส่วนจำกัด|ห้างหุ้นส่วนสามัญ|บริษัท|บจก\.?|หจก\.?|หสน\.?|\(?มหาชน\)?|จำกัด|ร้าน"
    r"|company\s+limited|co\.?\s*(?:,\s*)?ltd\.?|limited|ltd\.?|[\s.,\-()\"'&/]",
    re.IGNORECASE,
)


def _normalize_vendor_name(name):
    return _VENDOR_NAME_NOISE.sub("", name or "").lower()


def _similar_vendor_names(name, exclude_candidate_pk=None):
    """ร้านใน Distributor / ใบขอเพิ่มอื่น ที่ชื่อตรงกันเมื่อตัดคำนำหน้านิติบุคคลออก (ใช้เตือน ไม่บล็อก)"""
    key = _normalize_vendor_name(name)
    if len(key) < 2:
        return []
    found = [
        f"{n} (รหัส {pk})"
        for pk, n in Distributor.objects.values_list("id", "name")
        if _normalize_vendor_name(n) == key
    ]
    found += [
        f"{n} (ใบขอเพิ่ม)"
        for pk, n in DistributorCandidate.objects.exclude(pk=exclude_candidate_pk).values_list("pk", "name")
        if _normalize_vendor_name(n) == key
    ]
    return found[:5]


SIMILAR_VENDOR_LIMIT = 10


def _vendor_match_score(key, other):
    """ความใกล้ของชื่อ (ตัดคำนำหน้านิติบุคคลแล้ว): 3 = ตรงกัน, 2 = มีคำที่พิมพ์อยู่ในชื่อ, 1 = สะกดใกล้เคียง, 0 = ไม่เข้า"""
    from difflib import SequenceMatcher
    if not other:
        return 0
    if other == key:
        return 3
    if key in other or (len(other) >= 3 and other in key):
        return 2
    # พิมพ์ผิดตัวสองตัว เช่น "เคาไฟ" กับ "เตาไฟการช่าง": เทียบกับทุกช่วงของชื่อที่ยาวเท่ากัน
    if len(key) >= 4:
        n = len(key)
        matcher = SequenceMatcher(None, "", key)  # seq2 = คำที่พิมพ์ คำนวณครั้งเดียว
        for i in range(max(len(other) - n, 0) + 1):
            matcher.set_seq1(other[i:i + n])
            if matcher.quick_ratio() >= 0.8 and matcher.ratio() >= 0.8:
                return 1
    return 0


def similar_vendors(name, exclude_candidate_pk=None, limit=SIMILAR_VENDOR_LIMIT):
    """ร้านในระบบ + ใบขอเพิ่มที่ยังไม่อนุมัติ ที่ชื่อคล้ายกับที่พิมพ์ เรียงจากใกล้สุด -> (รายการ, จำนวนที่เจอทั้งหมด)"""
    from urllib.parse import quote
    key = _normalize_vendor_name(_BRANCH_SUFFIX.sub("", (name or "").strip()[:255]))
    if len(key) < 2:
        return [], 0
    found = []
    for pk, prefix, n in Distributor.objects.values_list("id", "prefix__name", "name"):
        score = _vendor_match_score(key, _normalize_vendor_name(_BRANCH_SUFFIX.sub("", (n or "").strip())))
        if score:
            found.append((score, {
                "name": f"{prefix} {n}" if prefix else (n or ""),
                "kind": "distributor",
                "label": f"ในระบบ · รหัส {pk}",
                "url": f"{reverse('viewVendorReport')}?distributor_id_from={quote(pk)}&distributor_id_to={quote(pk)}",
            }))
    # ใบที่อนุมัติแล้วมีอยู่ใน Distributor แล้ว ไม่แสดงซ้ำ
    candidates = (
        DistributorCandidate.objects.exclude(pk=exclude_candidate_pk)
        .exclude(status=DistributorCandidate.STATUS_APPROVED)
        .values_list("pk", "prefix__name", "name", "status")
    )
    status_names = dict(DistributorCandidate.STATUS_CHOICES)
    for pk, prefix, n, status in candidates:
        score = _vendor_match_score(key, _normalize_vendor_name(_BRANCH_SUFFIX.sub("", (n or "").strip())))
        if score:
            found.append((score, {
                "name": f"{prefix} {n}" if prefix else (n or ""),
                "kind": "candidate",
                "label": f"ใบขอเพิ่ม · {status_names.get(status, status)}",
                "url": reverse("distributorCandidateDetail", args=[pk]),
            }))
    found.sort(key=lambda item: (-item[0], item[1]["name"]))
    return [item for _, item in found[:limit]], len(found)


@login_required(login_url='signIn')
@_distributor_member_only
def distributorCandidateSimilar(request):
    """ค้นชื่อร้านที่คล้ายกันตอนพิมพ์ชื่อในฟอร์มขอเพิ่ม Supplier (แสดงให้ดูเฉยๆ ผู้ใช้ตัดสินใจเอง)"""
    exclude = request.GET.get("exclude")
    results, total = similar_vendors(request.GET.get("q"), exclude_candidate_pk=int(exclude) if (exclude or "").isdigit() else None)
    return JsonResponse({"results": results, "total": total})


def _approver_only(view):
    """หน้าของผู้อนุมัติ: เฉพาะกลุ่ม ApproveDistributor คนอื่นกลับไปหน้ารายการผู้จัดจำหน่าย"""
    from functools import wraps

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_approve_distributor(request.user):
            messages.error(request, "หน้านี้สำหรับผู้อนุมัติผู้จัดจำหน่าย (กลุ่ม ApproveDistributor) เท่านั้น")
            return redirect("distributorCandidateList" if can_use_distributor_menu(request.user) else "home")
        return view(request, *args, **kwargs)
    return wrapper


@login_required(login_url='signIn')
@_approver_only
def distributorApproveList(request):
    """หน้าผู้อนุมัติ: คิวใบขอเพิ่ม Supplier ที่รออนุมัติ + ประวัติที่พิจารณาแล้ว"""
    tabs = [
        (DistributorCandidate.STATUS_SUBMITTED, "รออนุมัติ"),
        (DistributorCandidate.STATUS_APPROVED, "อนุมัติแล้ว"),
        (DistributorCandidate.STATUS_REJECTED, "ไม่อนุมัติ"),
    ]
    status = request.GET.get("status")
    if status not in dict(tabs):
        status = DistributorCandidate.STATUS_SUBMITTED
    candidates = DistributorCandidate.objects.filter(status=status).select_related("requested_by", "approved_by", "distributor")
    # คิวรออนุมัติ: ใบที่ส่งก่อนขึ้นก่อน / ประวัติ: ล่าสุดขึ้นก่อน
    candidates = candidates.order_by("submitted_at" if status == DistributorCandidate.STATUS_SUBMITTED else "-approved_at")
    page = Paginator(candidates, 20).get_page(request.GET.get("page"))
    for c in page:
        c.evaluation = c.evaluate()
    status_counts = dict(DistributorCandidate.objects.values_list("status").annotate(c=Count("id")))
    return render(request, "report/distributorApprove.html", {
        "candidates": page,
        "status": status,
        "status_options": [{"value": k, "label": label, "count": status_counts.get(k, 0)} for k, label in tabs],
        **_vendor_menu("ap"),
    })


def _candidate_detail_context(request, pk):
    candidate = get_object_or_404(
        DistributorCandidate.objects.select_related("requested_by", "approved_by", "distributor"), pk=pk
    )
    return {"candidate": candidate, "evaluation": candidate.evaluate()}


@login_required(login_url='signIn')
@_distributor_member_only
def distributorCandidateDetail(request, pk):
    """หน้าผู้ขอ: ดูใบขอเพิ่ม Supplier และสถานะ (อ่านอย่างเดียว)"""
    context = _candidate_detail_context(request, pk)
    context["can_edit"] = _can_edit_candidate(request.user, context["candidate"])
    context.update(_vendor_menu("cand"))
    return render(request, "report/distributorCandidateDetail.html", context)


@login_required(login_url='signIn')
@_approver_only
def distributorApproveDetail(request, pk):
    """หน้าผู้อนุมัติ: ดูใบขอเพิ่ม Supplier + อนุมัติ / ไม่อนุมัติ"""
    context = _candidate_detail_context(request, pk)
    context["approve_view"] = True
    context["can_approve"] = context["candidate"].status == DistributorCandidate.STATUS_SUBMITTED
    context["suggested_distributor_id"] = suggest_distributor_id(context["candidate"].type_id, context["candidate"].name)
    context.update(_vendor_menu("ap"))
    return render(request, "report/distributorCandidateDetail.html", context)


# รหัส Supplier (รหัส Express) = XX Y ZZZ
#   XX  = id ของชนิดผู้จัดจำหน่าย (BaseDistributorType) 2 หลัก / ใบที่ไม่ได้เลือกชนิด ใช้ 01 (ทั่วไป)
#   Y   = พยัญชนะไทยตัวแรกของชื่อร้าน (ข้ามคำนำหน้า และสระหน้า เ แ โ ใ ไ)
#         ชื่อภาษาอังกฤษ: แปลงอักษรตัวแรกเป็นพยัญชนะไทยตามเสียงอ่าน (รหัสใน Express ใช้อักษรไทยเสมอ)
#   ZZZ = เลขรันต่อจากเลขมากสุดของ XX+Y เดียวกัน 3 หลัก
# คำนำหน้าบุคคล (นาย / นาง / คุณ) ไม่ตัด ตามรหัสเดิม เช่น "นาย วีรยุทร" = 01น009
_SUPPLIER_COMPANY_PREFIXES = ("ห้างหุ้นส่วนจำกัด", "ห้างหุ้นส่วนสามัญ", "บริษัท", "บจก.", "บจก", "หจก.", "หจก", "หสน.", "ร้าน")
_THAI_LEADING_VOWELS = "เแโใไ"
DEFAULT_SUPPLIER_TYPE_ID = "01"
# C อ่านได้ทั้ง ซ (Central) และ ค (Computer) ใช้ ค ซึ่งเจอบ่อยกว่า ผู้อนุมัติแก้ได้
_ENGLISH_TO_THAI_LETTER = {
    "A": "อ", "B": "บ", "C": "ค", "D": "ด", "E": "อ", "F": "ฟ", "G": "ก", "H": "ฮ", "I": "อ",
    "J": "จ", "K": "ค", "L": "ล", "M": "ม", "N": "น", "O": "อ", "P": "พ", "Q": "ค", "R": "ร",
    "S": "ส", "T": "ท", "U": "ย", "V": "ว", "W": "ว", "X": "อ", "Y": "ย", "Z": "ซ",
}


def _supplier_name_first_letter(name):
    """อักษรตัวแรกของชื่อร้านที่ใช้ตั้งรหัส (ข้ามคำนำหน้าบริษัท และสระหน้า) / None = ไม่มี"""
    text = (name or "").replace("\xa0", " ").strip()
    for prefix in _SUPPLIER_COMPANY_PREFIXES:
        if text.startswith(prefix):
            text = text[len(prefix):].lstrip(" .")
            break
    for ch in text:
        if ch in _THAI_LEADING_VOWELS:
            continue
        return ch
    return None


def supplier_code_letter(name):
    ch = _supplier_name_first_letter(name)
    if not ch:
        return None
    if "ก" <= ch <= "ฮ":
        return ch
    return _ENGLISH_TO_THAI_LETTER.get(ch.upper())


def suggest_distributor_id(type_id, name):
    """รหัส Supplier ถัดไปตามรูปแบบ XX Y ZZZ / None = สร้างไม่ได้ (ชื่อไม่ขึ้นต้นด้วยตัวอักษรไทยหรืออังกฤษ)"""
    xx = str(type_id or DEFAULT_SUPPLIER_TYPE_ID)
    y = supplier_code_letter(name)
    if not re.fullmatch(r"\d{2}", xx) or not y:
        return None
    group = xx + y
    used = {
        int(code[3:])
        for code in Distributor.objects.filter(id__startswith=group).values_list("id", flat=True)
        if len(code) == 6 and code[3:].isdigit()
    }
    number = max(used, default=0) + 1
    if number > 999:
        # มีรหัสเลข 999 ไปแล้ว (เช่นข้อมูลทดสอบ) ใช้เลขที่ยังว่างตัวแรกแทน
        number = next((n for n in range(1, 1000) if n not in used), None)
        if number is None:
            return None
    return f"{group}{number:03d}"


@login_required(login_url='signIn')
@_distributor_member_only
def distributorCandidatePrint(request, pk):
    """หน้าพิมพ์ใบ FM-PU-005 ขนาด A4 (กดพิมพ์ -> บันทึกเป็น PDF)"""
    candidate = get_object_or_404(
        DistributorCandidate.objects.select_related("requested_by", "approved_by", "distributor"), pk=pk
    )
    return render(request, "report/distributorCandidatePrint.html", {
        "candidate": candidate,
        "evaluation": candidate.evaluate(),
    })


@login_required(login_url='signIn')
@require_http_methods(["POST"])
def approveDistributorCandidate(request, pk):
    """อนุมัติ: สร้าง Distributor ใหม่ด้วยรหัส Express ที่กรอก + ข้อมูลจากใบขอเพิ่ม"""
    from django.db import transaction, IntegrityError
    if not is_approve_distributor(request.user):
        messages.error(request, "คุณไม่มีสิทธิ์อนุมัติผู้จัดจำหน่าย (ต้องอยู่ในกลุ่ม ApproveDistributor)")
        return redirect("distributorApproveDetail", pk)

    distributor_id = (request.POST.get("distributor_id") or "").strip()
    if not distributor_id:
        messages.error(request, "กรุณากรอกรหัส Supplier")
        return redirect("distributorApproveDetail", pk)
    # ใช้รหัสที่ระบบตั้งให้ (ไม่ได้แก้) -> ถ้ารหัสถูกใช้ไปก่อนกดอนุมัติ ให้รันเลขใหม่ได้ / รหัสที่พิมพ์เองต้องให้ผู้อนุมัติแก้เอง
    auto_code = distributor_id == (request.POST.get("suggested_distributor_id") or "").strip()
    renumbered_from = None

    try:
        with transaction.atomic():
            candidate = DistributorCandidate.objects.select_for_update().get(pk=pk)
            if candidate.status != DistributorCandidate.STATUS_SUBMITTED:
                messages.warning(request, f"ใบของร้าน {candidate.name} ไม่ได้อยู่ในสถานะรออนุมัติ")
                return redirect("distributorApproveDetail", pk)

            evaluation = candidate.evaluate()
            if evaluation["missing"] or not evaluation["mandatory_passed"]:
                failed = ", ".join(g["group"].name for g in evaluation["groups"] if not g["passed"])
                messages.error(request, f"อนุมัติไม่ได้ ไม่ผ่านเกณฑ์บังคับ: {failed or 'ตอบหลักเกณฑ์ไม่ครบ'}")
                return redirect("distributorApproveDetail", pk)

            taken = Distributor.objects.filter(place_source=candidate.place_source, place_id=candidate.place_id).first()
            if taken:
                messages.error(request, f"ร้านนี้ผูกกับผู้จัดจำหน่าย {taken.id} อยู่แล้ว")
                return redirect("distributorApproveDetail", pk)

            # check รหัสซ้ำอีกรอบตอนกดอนุมัติ (เปิดหน้าค้างไว้ คนอื่นอาจอนุมัติร้านอื่นด้วยรหัสเดียวกันไปแล้ว)
            if Distributor.objects.filter(id=distributor_id).exists():
                new_id = suggest_distributor_id(candidate.type_id, candidate.name) if auto_code else None
                if not new_id or new_id == distributor_id:
                    messages.error(request, f"รหัส {distributor_id} มีอยู่แล้ว กรุณาใช้รหัสอื่น")
                    return redirect("distributorApproveDetail", pk)
                renumbered_from, distributor_id = distributor_id, new_id
            # ตาราง Distributor จริงตั้ง vat_type_id เป็น NOT NULL (โมเดลเขียน null=True) ต้องใส่ทุกครั้ง
            # ใช้ชนิดภาษีที่ผู้ขอเลือกในใบ (บังคับเลือกตอนส่งฟอร์ม) ไม่รับค่าจากหน้าอนุมัติ
            vat_type = candidate.vat_type
            if vat_type is None:
                messages.error(request, "ใบนี้ยังไม่ได้ระบุชนิดภาษี อนุมัติไม่ได้")
                return redirect("distributorApproveDetail", pk)
            distributor = Distributor(
                id=distributor_id,
                prefix=candidate.prefix,
                name=candidate.name,
                credit=candidate.credit,
                address=candidate.address,
                tel=candidate.tel,
                contact=candidate.contact,
                fax=candidate.fax,
                other_contact=candidate.other_contact,
                tex=candidate.tax_id,
                vat_type=vat_type,
                type=candidate.type,
                genre=candidate.genre,
            )
            distributor.place_source = candidate.place_source
            distributor.place_id = candidate.place_id
            distributor.latitude = candidate.latitude
            distributor.longitude = candidate.longitude
            # force_insert: ถ้ามีคนบันทึกรหัสเดียวกันตัดหน้าในจังหวะเดียวกัน ให้ error แทนการเขียนทับร้านเดิม
            distributor.save(force_insert=True)

            candidate.status = DistributorCandidate.STATUS_APPROVED
            candidate.approved_by = request.user
            candidate.approved_at = timezone.now()
            candidate.distributor = distributor
            candidate.save()
    except DistributorCandidate.DoesNotExist:
        messages.error(request, "ไม่พบใบขอเพิ่มที่ต้องการอนุมัติ")
        return redirect("distributorApproveList")
    except IntegrityError as e:
        # แสดงสาเหตุจริงจากฐานข้อมูล ไม่เดาว่าเป็นรหัสซ้ำ
        messages.error(request, f"บันทึกไม่สำเร็จ: {e}")
        return redirect("distributorApproveDetail", pk)

    if renumbered_from:
        messages.warning(
            request,
            f"อนุมัติแล้ว: เพิ่มร้าน {candidate.name} เป็น Supplier รหัส {distributor.id} "
            f"(รหัส {renumbered_from} ถูกใช้ไปแล้วก่อนกดอนุมัติ ระบบรันเลขใหม่ให้)",
        )
        return redirect("distributorApproveList")
    messages.success(request, f"อนุมัติแล้ว: เพิ่มร้าน {candidate.name} เป็น Supplier รหัส {distributor.id}")
    return redirect("distributorApproveList")


@login_required(login_url='signIn')
@require_http_methods(["POST"])
def rejectDistributorCandidate(request, pk):
    if not is_approve_distributor(request.user):
        messages.error(request, "คุณไม่มีสิทธิ์อนุมัติผู้จัดจำหน่าย (ต้องอยู่ในกลุ่ม ApproveDistributor)")
        return redirect("distributorApproveDetail", pk)
    updated = DistributorCandidate.objects.filter(pk=pk, status=DistributorCandidate.STATUS_SUBMITTED).update(
        status=DistributorCandidate.STATUS_REJECTED,
        approved_by=request.user,
        approved_at=timezone.now(),
        reject_reason=(request.POST.get("reject_reason") or "").strip() or None,
    )
    if not updated:
        messages.warning(request, "ใบนี้ไม่ได้อยู่ในสถานะรออนุมัติ")
        return redirect("distributorApproveDetail", pk)
    messages.success(request, "บันทึกผล ไม่ผ่านการคัดเลือก แล้ว")
    return redirect("distributorApproveList")


# ---------------- จัดการหลักเกณฑ์ใบขอเพิ่ม Supplier (FM-PU-005) ----------------

def _requirement_label(rule):
    """ข้อความ "ต้องผ่านไหม" ในหน้ารายการ แทนการแสดงชื่อกลุ่มเกณฑ์บังคับ"""
    if rule.parent_id:
        return f"นับรวมในข้อ {rule.parent.code}"
    group = rule.mandatory_group
    if group is None:
        return ""
    others = [r for r in group.rules.all() if r.pk != rule.pk]
    if not others:
        return "บังคับ"
    return "บังคับ (ใช้ " + ", ".join(f"ข้อ {r.code}" for r in others) + " แทนได้)"


@login_required(login_url='signIn')
@_approver_only
def distributorRuleList(request):
    """หน้าจัดการหลักเกณฑ์ (เรียงแบบต้นไม้: ข้อย่อยต่อท้ายข้อหลัก)"""
    from stock.models import DistributorRule

    rules = list(
        DistributorRule.objects.select_related("parent", "mandatory_group")
        .prefetch_related("mandatory_group__rules")
        .annotate(answer_count=Count("answers", distinct=True), child_count=Count("children", distinct=True))
    )
    children = {}
    for r in rules:
        children.setdefault(r.parent_id, []).append(r)

    rows = []

    def walk(parent_id, depth):
        siblings = children.get(parent_id, [])
        for i, r in enumerate(siblings):
            rows.append({
                "rule": r,
                "depth": depth,
                "requirement": _requirement_label(r),
                "can_delete": not r.answer_count and not r.child_count,
                "can_up": i > 0,
                "can_down": i < len(siblings) - 1,
                # ข้อหลักปิด -> ข้อย่อยปิดตาม (ไม่แสดงในฟอร์ม)
                "parent_off": bool(r.parent_id and not r.parent.is_active),
            })
            walk(r.pk, depth + 1)

    walk(None, 0)
    return render(request, "report/distributorRule.html", {"rows": rows})


def _rule_form_page(request, instance, title):
    from stock.forms import DistributorRuleForm

    form = DistributorRuleForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        rule = form.save()
        messages.success(request, f"บันทึกข้อ {rule.code} แล้ว")
        return redirect(reverse("distributorRuleList") + f"#rule-{rule.pk}")
    return render(request, "report/distributorRuleEdit.html", {
        "form": form,
        "title": title,
        "rule": instance,
        "parent_options": form.parent_options(),
        "next_main_code": form.suggest_code(),
        "children": instance.children.order_by("order", "id") if instance.pk else [],
    })


@login_required(login_url='signIn')
@_approver_only
def distributorRuleCreate(request):
    from stock.models import DistributorRule

    # ?parent=<id> = กด "+ ข้อย่อย" จากหน้ารายการ
    parent = DistributorRule.objects.filter(pk=request.GET.get("parent"), parent__isnull=True).first()
    title = f"เพิ่มข้อย่อยของข้อ {parent.code}" if parent else "เพิ่มหลักเกณฑ์"
    return _rule_form_page(request, DistributorRule(parent=parent), title)


@login_required(login_url='signIn')
@_approver_only
def distributorRuleEdit(request, pk):
    from stock.models import DistributorRule

    rule = get_object_or_404(DistributorRule, pk=pk)
    return _rule_form_page(request, rule, f"แก้ไขข้อ {rule.code}")


@login_required(login_url='signIn')
@_approver_only
@require_http_methods(["POST"])
def distributorRuleToggle(request, pk):
    """เปิด / ปิดใช้งานหลักเกณฑ์ (ปิด = ไม่แสดงในฟอร์มใหม่ คำตอบเดิมยังอยู่)"""
    from stock.models import DistributorRule

    rule = get_object_or_404(DistributorRule, pk=pk)
    rule.is_active = not rule.is_active
    rule.save(update_fields=["is_active"])
    messages.success(request, f"{'เปิด' if rule.is_active else 'ปิด'}ใช้งานข้อ {rule.code} แล้ว")
    return redirect(reverse("distributorRuleList") + f"#rule-{rule.pk}")


@login_required(login_url='signIn')
@_approver_only
@require_http_methods(["POST"])
def distributorRuleMove(request, pk, direction):
    """ย้ายขึ้น / ลงหนึ่งตำแหน่ง ในกลุ่มพี่น้องเดียวกัน (ข้อหลักด้วยกัน หรือข้อย่อยใต้ข้อเดียวกัน)"""
    from django.db import transaction
    from stock.forms import sync_rule_groups
    from stock.models import DistributorRule

    if direction not in ("up", "down"):
        from django.http import Http404
        raise Http404
    rule = get_object_or_404(DistributorRule, pk=pk)
    siblings = list(DistributorRule.objects.filter(parent_id=rule.parent_id).order_by("order", "id"))
    i = siblings.index(rule)
    j = i - 1 if direction == "up" else i + 1
    if 0 <= j < len(siblings):
        siblings[i], siblings[j] = siblings[j], siblings[i]
        with transaction.atomic():
            # จัดลำดับใหม่ทั้งชุด กันกรณี order ซ้ำกัน
            for n, r in enumerate(siblings, start=1):
                if r.order != n * 10:
                    r.order = n * 10
                    r.save(update_fields=["order"])
            sync_rule_groups()
    return redirect(reverse("distributorRuleList") + f"#rule-{rule.pk}")


@login_required(login_url='signIn')
@_approver_only
@require_http_methods(["POST"])
def distributorRuleDelete(request, pk):
    """ลบได้เฉพาะข้อที่ยังไม่มีคนตอบและไม่มีข้อย่อย ที่เหลือให้ปิดใช้งานแทน"""
    from django.db.models import ProtectedError
    from stock.forms import sync_rule_groups
    from stock.models import DistributorRule

    rule = get_object_or_404(DistributorRule, pk=pk)
    label = f"ข้อ {rule.code} {rule.name}"
    try:
        rule.delete()
    except ProtectedError:
        messages.error(request, f"ลบ \"{label}\" ไม่ได้ เพราะมีคำตอบในใบขอเพิ่มแล้ว หรือมีข้อย่อย ให้ปิดใช้งานแทน")
    else:
        sync_rule_groups()
        messages.success(request, f"ลบ \"{label}\" แล้ว")
    return redirect(reverse("distributorRuleList"))


def _vendor_excel_response(title, headers, rows, filename, footer_lines=(), link_column=None):
    """สร้างไฟล์ .xlsx: หัวตารางตัวหนา + ตรึงแถวหัว + ปรับความกว้างคอลัมน์ / link_column = index คอลัมน์ที่เป็นลิงก์"""
    wb = Workbook()
    ws = wb.active
    ws.title = title

    ws.append(headers)
    header_fill = PatternFill("solid", fgColor="343A40")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"

    for row in rows:
        ws.append(row)
        # ข้อมูลจากผู้ใช้ที่ขึ้นต้นด้วย "=" openpyxl จะบันทึกเป็นสูตร (เปิดไฟล์แล้วสูตรทำงาน) -> เก็บเป็นข้อความ
        for cell in ws[ws.max_row]:
            if cell.data_type == "f":
                cell.data_type = "s"
        if link_column is not None:
            cell = ws.cell(row=ws.max_row, column=link_column + 1)
            if cell.value:
                cell.hyperlink = cell.value
                cell.value = "เปิด Google Map"
                cell.font = Font(color="0563C1", underline="single")

    for line in footer_lines:
        ws.append([])
        ws.append([line])

    for idx, header in enumerate(headers, start=1):
        values = [str(header)] + [str(r[idx - 1]) for r in rows if idx - 1 < len(r) and r[idx - 1] is not None]
        ws.column_dimensions[get_column_letter(idx)].width = min(max(len(v) for v in values) + 4, 60)

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f"attachment; filename={filename}"
    wb.save(response)
    return response


@login_required(login_url='signIn')
@_distributor_member_only
def exportExcelVendor(request):
    """export ตารางผู้จัดจำหน่ายในระบบ ทุกแถวตามตัวกรองปัจจุบัน (ไม่ตัดหน้า)"""
    from stock.filters import DistributorFilter
    queryset = Distributor.objects.select_related(
        "prefix", "type", "genre", "credit", "vat_type", "affiliated"
    ).order_by("-created", "-id")
    vendors = DistributorFilter(request.GET, queryset=queryset).qs

    headers = [
        "รหัส", "คำนำหน้า", "ชื่อผู้จัดจำหน่าย", "ชนิด", "ประเภท", "เครดิต", "ชนิดภาษี",
        "ที่อยู่", "เบอร์โทร", "แฟกซ์", "ช่องทางติดต่ออื่นๆ", "ผู้ติดต่อ", "เลขประจำตัวผู้เสียภาษี", "สังกัดบริษัท", "วันที่สร้าง",
    ]
    rows = [
        [
            v.id,
            str(v.prefix) if v.prefix else None,
            v.name,
            str(v.type) if v.type else None,
            str(v.genre) if v.genre else None,
            str(v.credit) if v.credit else None,
            str(v.vat_type) if v.vat_type else None,
            v.address,
            v.tel,
            v.fax,
            v.other_contact,
            v.contact,
            v.tex,
            str(v.affiliated) if v.affiliated else None,
            v.created,
        ]
        for v in vendors
    ]
    return _vendor_excel_response("ผู้จัดจำหน่ายในระบบ", headers, rows, "Vendor_Report.xlsx")


@login_required(login_url='signIn')
@_distributor_member_only
def exportExcelExternalVendor(request):
    """export ตารางผู้จัดจำหน่ายอื่นๆ ทุกแถวตามตัวกรองปัจจุบัน (ไม่ตัดหน้า)"""
    ext = _external_vendor_data(request)

    # เงื่อนไข TomTom ข้อ 11.4 / 11.6.1: ห้ามเก็บผลลัพธ์หรือนำไปสร้างฐานข้อมูลของเรา
    if ext["source"] == "tomtom":
        return HttpResponse(
            "ไม่สามารถ export ข้อมูลจาก TomTom ได้ เพราะเงื่อนไขการใช้งานของ TomTom ห้ามเก็บผลลัพธ์ไว้ "
            "กรุณาเปลี่ยนแหล่งข้อมูลเป็น OpenStreetMap แล้ว export ใหม่",
            status=403, content_type="text/plain; charset=utf-8",
        )
    if not ext["lat"] or not ext["lng"]:
        return HttpResponse("กรุณาระบุตำแหน่ง (lat/lng) ก่อน export", status=400, content_type="text/plain; charset=utf-8")

    headers = ["#", "ชื่อผู้จัดจำหน่าย", "สถานะในระบบ", "หมวดฝ่ายซื้อ", "ประเภทร้าน", "ที่อยู่", "เบอร์โทร", "Latitude", "Longitude", "แผนที่"]
    rows = [
        [
            i,
            ev["name"],
            ev["system_status_label"] + (f" ({ev['distributor_id']})" if ev["distributor_id"] else ""),
            ev["category_label"],
            ev["shop_type_label"],
            ev["address"],
            ev["phone"],
            ev["lat"],
            ev["lng"],
            f"https://www.google.com/maps/search/?api=1&query={ev['lat']},{ev['lng']}" if ev["lat"] is not None and ev["lng"] is not None else None,
        ]
        for i, ev in enumerate(ext["vendors"], start=1)
    ]
    footer = [
        f"ตำแหน่ง {ext['lat']}, {ext['lng']} รัศมี {ext['radius_km']} กม."
        + (f" คำค้น: {ext['keyword']}" if ext["keyword"] else ""),
        "ข้อมูลร้านค้า © OpenStreetMap contributors (ODbL)",
    ]
    return _vendor_excel_response("ผู้จัดจำหน่ายอื่นๆ", headers, rows, "External_Vendor_Report.xlsx", footer, link_column=9)


# หมวดฝ่ายซื้อ -> วิธีค้นใน Google Places API (New)
# "types" = ค้นด้วย Nearby Search ตามประเภทของ Google (ประเภทละ 1 request ได้สูงสุด 20 ร้าน)
# "queries" = Google ไม่มีประเภทเครื่องเขียน/อุปกรณ์สำนักงาน จึงใช้ Text Search ด้วยคำค้นแทน
GOOGLE_PURCHASING_SEARCHES = {
    "construction": {"types": ["hardware_store", "home_improvement_store", "building_materials_store"]},
    "office": {"queries": ["เครื่องเขียน", "อุปกรณ์สำนักงาน", "ร้านถ่ายเอกสาร"]},
    "parts": {"types": ["auto_parts_store", "tire_shop", "car_repair"]},
}
GOOGLE_TYPE_CATEGORIES = {
    t: key for key, spec in GOOGLE_PURCHASING_SEARCHES.items() for t in spec.get("types", [])
}

# ใช้เฉพาะ field ระดับ Pro (ฟรี 5,000 ครั้ง/เดือน) ถ้าเพิ่มเบอร์โทร (nationalPhoneNumber) จะกลายเป็นระดับ Enterprise
GOOGLE_PLACE_FIELDS = [
    "id", "displayName", "formattedAddress", "location", "types",
    "primaryType", "primaryTypeDisplayName", "googleMapsUri", "businessStatus",
]


def _google_places_post(url, body, field_mask):
    try:
        response = requests.post(
            url,
            json=body,
            headers={
                "X-Goog-Api-Key": settings.GOOGLE_MAPS_API_KEY,
                "X-Goog-FieldMask": field_mask,
            },
            timeout=30,
        )
    except requests.RequestException as e:
        print(f"Google Places API request failed: {e}")
        return None
    if response.status_code != 200:
        print(f"Google Places API error: {response.status_code} - {response.text[:300]}")
        return None
    return response.json()


def fetch_vendors_from_google_maps(lat, lng, radius=10000, keyword=None, category=None, max_text_pages=1):
    """
    ดึงร้านค้า/ผู้จำหน่ายจาก Google Places API (New)
    ต้องผูกบัตรใน Google Cloud / ฟรีเดือนละ 5,000 request (Nearby Search Pro, Text Search Pro แยกโควตากัน)
    - keyword: Text Search ค้นคำนั้นรอบจุด (หน้าละ 20 ร้าน สูงสุด max_text_pages หน้า)
    - category ("construction" / "office" / "parts" / "purchasing"): ค้นตาม GOOGLE_PURCHASING_SEARCHES
    - ไม่ส่งทั้งคู่: Nearby Search ทุกประเภท 20 ร้าน
    เงื่อนไขของ Google: ห้าม cache ข้อมูลร้าน (เก็บได้เฉพาะ place_id) จึงไม่มี cache ในฟังก์ชันนี้
    """
    if not settings.GOOGLE_MAPS_API_KEY:
        print("ไม่พบ GOOGLE_MAPS_API_KEY ใน environment variable")
        return []

    lat = float(lat)
    lng = float(lng)
    radius = float(min(int(radius), 50000))
    circle = {"center": {"latitude": lat, "longitude": lng}, "radius": radius}
    place_mask = ",".join(f"places.{f}" for f in GOOGLE_PLACE_FIELDS)

    nearby_types = []
    text_queries = []  # (คำค้น, หมวดฝ่ายซื้อของคำค้นนั้น)
    if keyword:
        text_queries = [(keyword.strip(), None)]
    elif category:
        keys = list(GOOGLE_PURCHASING_SEARCHES) if category == "purchasing" else [category]
        for key in keys:
            spec = GOOGLE_PURCHASING_SEARCHES.get(key, {})
            nearby_types += spec.get("types", [])
            text_queries += [(q, key) for q in spec.get("queries", [])]
    else:
        nearby_types = [None]

    places = []  # (place, หมวดที่มาจากคำค้น)
    for place_type in nearby_types:
        body = {
            "locationRestriction": {"circle": circle},
            "maxResultCount": 20,
            "rankPreference": "DISTANCE",
            "languageCode": "th",
            "regionCode": "TH",
        }
        if place_type:
            body["includedTypes"] = [place_type]
        data = _google_places_post("https://places.googleapis.com/v1/places:searchNearby", body, place_mask)
        if data is None:
            break
        places += [(p, None) for p in data.get("places", [])]

    for query, query_category in text_queries:
        # Text Search จำกัดพื้นที่แบบวงกลมไม่ได้ ใช้ locationBias (เน้นรอบจุด) แล้วกรองระยะเองด้านล่าง
        body = {
            "textQuery": query,
            "pageSize": 20,
            "locationBias": {"circle": circle},
            "languageCode": "th",
            "regionCode": "TH",
        }
        for _ in range(max_text_pages):
            data = _google_places_post("https://places.googleapis.com/v1/places:searchText", body, place_mask + ",nextPageToken")
            if data is None:
                break
            places += [(p, query_category) for p in data.get("places", [])]
            if not data.get("nextPageToken"):
                break
            body["pageToken"] = data["nextPageToken"]

    import math
    results = []
    seen = set()
    for place, query_category in places:
        if place.get("id") in seen:
            continue
        seen.add(place.get("id"))
        location = place.get("location", {})
        p_lat, p_lng = location.get("latitude"), location.get("longitude")
        distance_m = None
        if p_lat is not None and p_lng is not None:
            # haversine
            dlat = math.radians(p_lat - lat)
            dlng = math.radians(p_lng - lng)
            a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat)) * math.cos(math.radians(p_lat)) * math.sin(dlng / 2) ** 2
            distance_m = round(6371000 * 2 * math.asin(math.sqrt(a)))
            if distance_m > radius:
                continue

        types = place.get("types", [])
        category_key = GOOGLE_TYPE_CATEGORIES.get(place.get("primaryType")) or next(
            (GOOGLE_TYPE_CATEGORIES[t] for t in types if t in GOOGLE_TYPE_CATEGORIES), query_category
        )
        results.append({
            "name": place.get("displayName", {}).get("text"),
            "shop_type": place.get("primaryType"),
            "shop_type_display": place.get("primaryTypeDisplayName", {}).get("text"),
            "types": types,
            "category": category_key,
            "address": place.get("formattedAddress"),
            "lat": p_lat,
            "lng": p_lng,
            "distance_m": distance_m,
            "business_status": place.get("businessStatus"),
            "google_maps_uri": place.get("googleMapsUri"),
            "place_id": place.get("id"),
        })

    results.sort(key=lambda r: r["distance_m"] if r["distance_m"] is not None else float("inf"))

    print(f"พบร้านค้าจาก Google ทั้งหมด {len(results)} ร้าน (ยิง {len(nearby_types)} nearby + {len(text_queries)} text search)")

    return results


def test_google_view(request, lat, lng):
    """
    view สำหรับทดสอบ fetch_vendors_from_google_maps ผ่าน browser
    เรียกด้วย path param เช่น /test/google/view/13.7563/100.5018/
    query string: ?category=construction|office|parts|purchasing  ?keyword=เครื่องเขียน  ?radius=5000 (เมตร)
    """
    try:
        lat_f, lng_f = float(lat), float(lng)
        radius = int(request.GET.get("radius", 10000))
    except ValueError:
        return JsonResponse({"error": "lat/lng/radius ต้องเป็นตัวเลข"}, status=400, json_dumps_params={"ensure_ascii": False})

    results = fetch_vendors_from_google_maps(
        lat_f, lng_f, radius=radius,
        keyword=request.GET.get("keyword"),
        category=request.GET.get("category"),
    )

    return JsonResponse({"count": len(results), "results": results}, json_dumps_params={"ensure_ascii": False})


OSM_SHOP_TYPE_LABELS = {
    "hardware": "ฮาร์ดแวร์",
    "doityourself": "วัสดุก่อสร้าง / DIY",
    "trade": "วัสดุก่อสร้าง / ค้าส่ง",
    "building_materials": "วัสดุก่อสร้าง",
    "paint": "สี",
    "electrical": "อุปกรณ์ไฟฟ้า",
    "tools": "เครื่องมือช่าง",
    "stationery": "เครื่องเขียน",
    "copyshop": "ถ่ายเอกสาร",
    "car_parts": "อะไหล่รถยนต์",
    "car_repair": "ซ่อมรถยนต์",
    "tyres": "ยางรถยนต์",
    "motorcycle": "รถจักรยานยนต์",
    "computer": "คอมพิวเตอร์",
    "electronics": "เครื่องใช้ไฟฟ้า / อิเล็กทรอนิกส์",
    "mobile_phone": "โทรศัพท์มือถือ",
    "furniture": "เฟอร์นิเจอร์",
    "gas": "แก๊ส",
    "agrarian": "การเกษตร",
    "convenience": "ร้านสะดวกซื้อ",
    "supermarket": "ซูเปอร์มาร์เก็ต",
    "clothes": "เสื้อผ้า",
    "construction": "รับเหมา / วัสดุก่อสร้าง",
    "lighting": "โคมไฟ / หลอดไฟ",
    "flooring": "พื้น / กระเบื้องปูพื้น",
    "tiles": "กระเบื้อง",
    "bathroom_furnishing": "สุขภัณฑ์",
    "kitchen": "ชุดครัว",
    "glaziery": "กระจก",
    "rope": "เชือก",
    "printing": "โรงพิมพ์",
    "office_supplies": "อุปกรณ์สำนักงาน",
    "printer_ink": "หมึกพิมพ์",
    "motorcycle_repair": "ซ่อมรถจักรยานยนต์",
    "truck": "รถบรรทุก",
    "truck_repair": "ซ่อมรถบรรทุก",
    "safety_equipment": "อุปกรณ์เซฟตี้",
    "weighing_scales": "เครื่องชั่ง",
    "oxygen": "ออกซิเจน / แก๊สอุตสาหกรรม",
}

# หมวดของฝ่ายซื้อ (issue #44) -> ประเภทร้านของ OpenStreetMap ที่นับเข้าหมวดนั้น
PURCHASING_CATEGORIES = [
    ("construction", "วัสดุก่อสร้าง/ฮาร์ดแวร์", {
        "hardware", "doityourself", "trade", "building_materials", "construction",
        "paint", "electrical", "lighting", "flooring", "tiles",
        "bathroom_furnishing", "kitchen", "glaziery", "rope",
    }),
    ("office", "อุปกรณ์สำนักงาน/เครื่องเขียน", {
        "stationery", "copyshop", "printing", "office_supplies", "printer_ink", "computer",
    }),
    ("parts", "อะไหล่/เครื่องมืออุตสาหกรรม", {
        "car_parts", "car_repair", "tyres", "motorcycle", "motorcycle_repair",
        "truck", "truck_repair", "tools", "safety_equipment", "weighing_scales",
        "oxygen", "gas", "agrarian",
    }),
]
PURCHASING_CATEGORY_LABELS = dict((key, label) for key, label, _ in PURCHASING_CATEGORIES)
PURCHASING_CATEGORY_LABELS["other"] = "อื่นๆ"


def osm_shop_type_label(shop_type):
    if not shop_type:
        return "ไม่ระบุ"
    thai = OSM_SHOP_TYPE_LABELS.get(shop_type)
    return f"{thai} ({shop_type})" if thai else shop_type


def purchasing_category(shop_type):
    # OSM บางร้านใส่หลายประเภทคั่นด้วย ; เช่น "department_store;wholesale"
    for part in (shop_type or "").split(";"):
        for key, _, types in PURCHASING_CATEGORIES:
            if part.strip() in types:
                return key
    return "other"


def fetch_vendors_from_openstreetmap(lat, lng, radius=10000, keyword=None):
    """
    ดึงร้านค้า/ผู้จำหน่ายจาก OpenStreetMap ผ่าน Overpass API
    ฟรี ไม่ต้องมี API key / ไม่ต้องผูกบัตรเครดิต
    radius หน่วยเมตร: รัศมีกว้างมาก (เช่น 50 กม. ในกรุงเทพฯ) server ฟรีมักตอบ 504 หมดเวลา
    """
    lat = round(float(lat), 4)
    lng = round(float(lng), 4)
    radius = int(radius)

    # เก็บผลไว้ 1 ชม. เปลี่ยน keyword / เปลี่ยนหน้า ไม่ต้องยิง Overpass ใหม่
    cache_key = f"osm_shops:{lat}:{lng}:{radius}"
    elements = cache.get(cache_key)

    if elements is None:
        overpass_url = "https://overpass-api.de/api/interpreter"
        query = f"""
        [out:json][timeout:25];
        (
          node["shop"](around:{radius},{lat},{lng});
          way["shop"](around:{radius},{lat},{lng});
        );
        out center tags;
        """
        headers = {"User-Agent": "djangostock-vendor-list/1.0"}

        response = None
        for attempt in range(2):
            try:
                response = requests.post(overpass_url, data={"data": query}, headers=headers, timeout=60)
            except requests.RequestException as e:
                print(f"Overpass API request failed: {e}")
                response = None
            if response is not None and response.status_code not in (429, 504):
                break
            time.sleep(3)

        if response is None or response.status_code != 200:
            status = response.status_code if response is not None else "no response"
            print(f"Overpass API error: {status}")
            return []

        elements = response.json().get("elements", [])
        cache.set(cache_key, elements, 60 * 60)

    results = []
    for element in elements:
        tags = element.get("tags", {})
        name = tags.get("name")
        if not name:
            continue

        if keyword:
            haystack = f"{name} {tags.get('shop', '')}".lower()
            if keyword.lower() not in haystack:
                continue

        if element.get("type") == "node":
            el_lat = element.get("lat")
            el_lng = element.get("lon")
        else:
            center = element.get("center", {})
            el_lat = center.get("lat")
            el_lng = center.get("lon")

        address_parts = [
            tags.get("addr:housenumber"),
            tags.get("addr:street"),
            tags.get("addr:subdistrict"),
            tags.get("addr:district"),
            tags.get("addr:city"),
        ]
        address = " ".join(p for p in address_parts if p)

        results.append({
            "name": name,
            "shop_type": tags.get("shop"),
            "address": address or None,
            "lat": el_lat,
            "lng": el_lng,
            "phone": tags.get("phone") or tags.get("contact:phone"),
            "osm_id": element.get("id"),
            "osm_type": element.get("type"),
        })

    print(f"พบร้านค้าจาก OpenStreetMap ทั้งหมด {len(results)} ร้าน")

    return results


def test_osm_view(request, lat, lng):
    """
    view สำหรับทดสอบ fetch_vendors_from_openstreetmap ผ่าน browser
    เรียกด้วย path param เช่น /test/osm/view/13.7563/100.5018/
    keyword ยังรับผ่าน query string ได้ เช่น ?keyword=hardware
    """
    keyword = request.GET.get("keyword")

    results = fetch_vendors_from_openstreetmap(lat, lng, keyword=keyword)

    return JsonResponse({"count": len(results), "results": results})


# รหัสหมวดของ TomTom (ดูทั้งหมดได้จาก /search/2/poiCategories.json) -> (หมวดฝ่ายซื้อ, ชื่อไทย)
# TomTom ไม่มีหมวดเครื่องเขียนแยก / ร้านฮาร์ดแวร์ไทยส่วนใหญ่ถูกจัดเป็น Do-It-Yourself Centers
TOMTOM_CATEGORIES = {
    9361069: ("construction", "ฮาร์ดแวร์"),
    9361030: ("construction", "ฮาร์ดแวร์ / วัสดุก่อสร้าง / DIY"),
    9361042: ("construction", "วัสดุและอุปกรณ์ก่อสร้าง"),
    9361035: ("construction", "สี / ตกแต่ง"),
    9361034: ("construction", "โคมไฟ / หลอดไฟ"),
    9361033: ("construction", "ครัว / สุขภัณฑ์"),
    9361080: ("construction", "กระจก / หน้าต่าง"),
    9361014: ("office", "อุปกรณ์สำนักงาน"),
    9361012: ("office", "คอมพิวเตอร์และอุปกรณ์"),
    9361047: ("office", "ถ่ายเอกสาร / การพิมพ์"),
    7310006: ("parts", "อะไหล่ / อุปกรณ์แต่งรถ"),
    7310007: ("parts", "ยางรถยนต์"),
    7310004: ("parts", "ซ่อมรถยนต์ / อะไหล่"),
    7310009: ("parts", "ซ่อมรถบรรทุก"),
    7310008: ("parts", "ซ่อมรถจักรยานยนต์"),
    9361073: ("parts", "อุปกรณ์การเกษตร"),
}
TOMTOM_PURCHASING_IDS = {}
for _tt_id, (_tt_key, _) in TOMTOM_CATEGORIES.items():
    TOMTOM_PURCHASING_IDS.setdefault(_tt_key, []).append(_tt_id)


def fetch_vendors_from_tomtom(lat, lng, radius=10000, keyword=None, category_ids=None, max_pages=3):
    """
    ดึงร้านค้า/ผู้จำหน่ายจาก TomTom Search API (ข้อมูล POI เชิงพาณิชย์ของ TomTom คล้าย Google)
    ฟรี 20,000 request/เดือน ไม่ต้องผูกบัตร ใช้เกินโควตาแล้ว TomTom ตอบ 429 (ไม่เรียกเก็บเงิน ถ้าไม่ได้เติมเงินไว้)
    - มี keyword: poiSearch ค้นจากชื่อร้าน/หมวด แบ่งหน้าได้ ไม่เกิน max_pages หน้า (หน้าละ 100)
    - ไม่มี keyword แต่มี category_ids: nearbySearch แยกทีละหมวด เพราะ nearbySearch ได้สูงสุด 100 ร้านต่อครั้ง
    - ไม่มีทั้งคู่: nearbySearch ทุกประเภทรอบจุด 100 ร้าน (ส่วนใหญ่เป็นร้านอาหาร โรงแรม)
    ทุกครั้งที่ยิง = 1 request ของโควตา
    """
    from urllib.parse import quote

    api_key = settings.TOMTOM_API_KEY
    if not api_key:
        print("ไม่พบ TOMTOM_API_KEY ใน environment variable")
        return []

    lat = round(float(lat), 4)
    lng = round(float(lng), 4)
    radius = min(int(radius), 50000)
    keyword = (keyword or "").strip()
    category_ids = sorted(int(i) for i in (category_ids or []))

    ids_key = ",".join(str(i) for i in category_ids)
    cache_key = f"tomtom_pois:{lat}:{lng}:{radius}:{quote(keyword.lower(), safe='')}:{ids_key}:{max_pages}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    base_params = {
        "key": api_key,
        "lat": lat,
        "lon": lng,
        "radius": radius,
        "limit": 100,
        "countrySet": "TH",
        "language": "th-TH",
    }

    # (url, params, จำนวนหน้าสูงสุด)
    if keyword:
        params = dict(base_params)
        if category_ids:
            params["categorySet"] = ids_key
        jobs = [(f"https://api.tomtom.com/search/2/poiSearch/{quote(keyword, safe='')}.json", params, max_pages)]
    elif category_ids:
        jobs = [("https://api.tomtom.com/search/2/nearbySearch/.json", dict(base_params, categorySet=str(i)), 1) for i in category_ids]
    else:
        jobs = [("https://api.tomtom.com/search/2/nearbySearch/.json", dict(base_params), 1)]

    results = []
    seen_ids = set()
    failed = False
    for url, params, pages in jobs:
        for page in range(pages):
            params["ofs"] = page * 100
            try:
                response = requests.get(url, params=params, timeout=30)
            except requests.RequestException as e:
                print(f"TomTom API request failed: {e}")
                failed = True
                break

            if response.status_code != 200:
                print(f"TomTom API error: {response.status_code} - {response.text[:200]}")
                failed = True
                break

            data = response.json()
            for item in data.get("results", []):
                if item.get("id") in seen_ids:
                    continue
                seen_ids.add(item.get("id"))
                poi = item.get("poi", {})
                address = item.get("address", {})
                position = item.get("position", {})
                categories = poi.get("categories", [])
                item_ids = [c.get("id") for c in poi.get("categorySet", [])]
                category_id = next((i for i in item_ids if i in TOMTOM_CATEGORIES), item_ids[0] if item_ids else None)
                results.append({
                    "name": poi.get("name"),
                    "shop_type": categories[0] if categories else None,
                    "categories": categories,
                    "category_id": category_id,
                    "address": address.get("freeformAddress"),
                    "lat": position.get("lat"),
                    "lng": position.get("lon"),
                    "phone": poi.get("phone"),
                    "url": poi.get("url"),
                    "distance_m": round(item["dist"]) if item.get("dist") is not None else None,
                    "tomtom_id": item.get("id"),
                })

            time.sleep(0.25)  # TomTom จำกัด 5 request/วินาที
            summary = data.get("summary", {})
            if params["ofs"] + summary.get("numResults", 0) >= summary.get("totalResults", 0):
                break
        if failed:
            break

    results.sort(key=lambda r: r["distance_m"] if r["distance_m"] is not None else float("inf"))

    # error แล้วไม่เก็บ cache จะได้ลองใหม่ได้ทันทีหลังแก้ key / รอโควตา
    if not failed:
        cache.set(cache_key, results, 60 * 60)

    print(f"พบร้านค้าจาก TomTom ทั้งหมด {len(results)} ร้าน")

    return results


def test_tomtom_view(request, lat, lng):
    """
    view สำหรับทดสอบ fetch_vendors_from_tomtom ผ่าน browser
    เรียกด้วย path param เช่น /test/tomtom/view/13.7563/100.5018/
    query string: ?keyword=hardware  ?radius=5000 (เมตร)
    """
    try:
        lat_f, lng_f = float(lat), float(lng)
        radius = int(request.GET.get("radius", 10000))
    except ValueError:
        return JsonResponse({"error": "lat/lng/radius ต้องเป็นตัวเลข"}, status=400, json_dumps_params={"ensure_ascii": False})

    keyword = request.GET.get("keyword")
    # ?category=construction / office / parts / purchasing (ทั้ง 3 หมวด)
    category = request.GET.get("category")
    if category == "purchasing":
        category_ids = list(TOMTOM_CATEGORIES)
    else:
        category_ids = TOMTOM_PURCHASING_IDS.get(category)

    results = fetch_vendors_from_tomtom(lat_f, lng_f, radius=radius, keyword=keyword, category_ids=category_ids)

    return JsonResponse({"count": len(results), "results": results}, json_dumps_params={"ensure_ascii": False})


##############################################################################
# ตั้งค่า Mine PO Spend Dashboard (จับคู่กลุ่มสินค้า / ราคาน้ำมันตลาด) ดู stock/po_spend_settings.py
##############################################################################

def _po_spend_only(view):
    """เฉพาะ superuser และกลุ่ม POSpend"""
    from functools import wraps

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not po_spend_settings.can_manage_po_spend(request.user):
            messages.error(request, "หน้านี้สำหรับผู้ดูแล Dashboard PO (กลุ่ม POSpend) เท่านั้น")
            return redirect("home")
        return view(request, *args, **kwargs)
    return wrapper


def _po_spend_menu(active):
    """ไฮไลต์เมนูย่อยของ "Dashboard PO" ใน sidebar (map / oil) และกางเมนูค้างไว้"""
    return {f"pos_{active}_page": "tab-active", "pos_show": "show"}


@login_required(login_url='signIn')
@_po_spend_only
def poSpendCategoryMap(request):
    """จับคู่กลุ่มสินค้า → ประเภทค่าใช้จ่าย ที่ Mine PO Spend Dashboard ใช้แยกยอด PO"""
    # ใช้ค่าคงที่ ไม่เอาค่าจาก request ไปต่อ URL ที่ redirect (CodeQL py/url-redirection)
    show = "unmapped" if request.GET.get("show") == "unmapped" else "all"
    if request.method == "POST":
        changed = po_spend_settings.save_mapping(request.POST)
        messages.success(request, "บันทึกการจับคู่แล้ว เปลี่ยน {} กลุ่ม".format(changed))
        return redirect("{}?show={}".format(reverse("poSpendCategoryMap"), show))

    rows = po_spend_settings.mapping_rows()
    types = list(PoSpendType.objects.order_by("sort_order", "id"))
    counts = {t.id: 0 for t in types}
    for row in rows:
        if row.spend_type_id:
            counts[row.spend_type_id] += 1
    unmapped = sum(1 for row in rows if not row.spend_type_id)
    return render(request, "poSpend/categoryMap.html", {
        "rows": [r for r in rows if show == "all" or not r.spend_type_id],
        "prefix_rows": [r for r in po_spend_settings.prefix_rows() if show == "all" or not r.spend_type_id],
        "types": [{"obj": t, "count": counts[t.id]} for t in types],
        "unmapped": unmapped,
        "total": len(rows),
        "show": show,
        **_po_spend_menu("map"),
    })


@login_required(login_url='signIn')
@_po_spend_only
def poSpendOilPrice(request):
    """ราคาน้ำมันตลาด (ดีเซล B7 บางจาก) รายวัน: รายการเดียว เพิ่ม/แก้/ลบ ราคาเดือนคำนวณจากราคารายวันเอง"""
    if request.method == "POST":
        action = request.POST.get("action")
        back = None  # ปีที่จะกลับไปดูหลังบันทึก
        try:
            if action == "save_daily":
                obj = po_spend_settings.save_daily_price(request.POST.get("day"), request.POST.get("price"))
                back = obj.date
                messages.success(request, "บันทึกราคาวันที่ {:%d/%m/%Y} = {} บาท/ลิตร แล้ว".format(obj.date, obj.price))
            elif action == "delete_daily":
                back = po_spend_settings.delete_daily_price(request.POST.get("day"))
                messages.success(request, "ลบราคาวันที่ {:%d/%m/%Y} แล้ว".format(back))
            elif action == "fetch":
                day, price = fetch_today()
                back = day
                if MarketOilPriceDaily.objects.filter(date=day, is_manual=True).exists():
                    messages.warning(request, "วันที่ {:%d/%m/%Y} แก้ราคาเองไว้ ({} บาท/ลิตร) จึงไม่เขียนทับด้วยราคาจากบางจาก".format(day, price))
                else:
                    messages.success(request, "ดึงราคาวันที่ {:%d/%m/%Y} ได้ {} บาท/ลิตร".format(day, price))
        except po_spend_settings.PriceFormError as exc:
            messages.error(request, str(exc))
        except (requests.RequestException, OilPriceError):
            messages.error(request, "ดึงราคาจากบางจากไม่สำเร็จ ลองใหม่ภายหลัง หรือเพิ่มราคาเอง")
        if back:
            # กลับไปที่เดือนที่กรองไว้ (ถ้ากรองอยู่) ให้เห็นแถวที่เพิ่งแก้
            month_back = back.month if request.POST.get("filter_month") else ""
            return redirect("{}?year={}&month={}".format(reverse("poSpendOilPrice"), back.year, month_back))
        return redirect("poSpendOilPrice")

    ensure_today_price()  # ยังไม่มีราคาวันนี้ (งานตั้งเวลาพลาด) ดึงให้เลย
    today = datetime.date.today()
    years = po_spend_settings.price_years(today)
    try:
        year = int(request.GET.get("year") or today.year)
    except ValueError:
        year = today.year
    try:
        month = int(request.GET.get("month") or 0)
    except ValueError:
        month = 0
    month = month if 1 <= month <= 12 else None
    return render(request, "poSpend/oilPrice.html", {
        "rows": po_spend_settings.daily_list(year, month),
        "month": month,
        "month_options": list(enumerate(po_spend_settings.TH_MONTHS, start=1)),
        "months": po_spend_settings.month_averages(year),
        "year": year,
        "years": years if year in years else sorted(years + [year], reverse=True),
        "today": today,
        "product_name": oil_price_product_name(),
        **_po_spend_menu("oil"),
    })


@login_required
def notificationBadgeCount(request):
    """คืนจำนวนแจ้งเตือนล่าสุดเป็น JSON ให้หน้าเว็บ poll ระหว่างเปิดค้างไว้

    เดิม badge อ่านค่าจาก context processor ตอน render หน้าเท่านั้น ผู้ใช้จึงต้อง
    รีโหลดหน้าก่อน ตัวเลขถึงจะขยับ endpoint นี้ให้ดึงค่าล่าสุดได้โดยไม่ต้องรีโหลด

    ใช้ companyVisibleTab ตัวเดียวกับที่ context processor ใช้ เพื่อไม่ให้ตรรกะ
    การเลือก session key (เคส ALL / บริษัทเดียว / L1 -> NUM_I1) แตกออกเป็นสองชุด
    ที่ต้องตามแก้คู่กัน

    import ในฟังก์ชันเพราะ stock.context_processors import จาก stock.views
    ไว้ตั้งแต่บนหัวไฟล์ ถ้า import ระดับโมดูลจะวนกลับมาเป็น circular import
    """
    from stock.context_processors import companyVisibleTab

    try:
        count = companyVisibleTab(request).get('global_notification_badge_count', 0)
    except Exception:
        count = 0

    response = JsonResponse({'count': count})
    # ห้าม cache -- ถ้าเบราว์เซอร์หรือ proxy เก็บไว้ ตัวเลขจะค้างเหมือนเดิม
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    return response


@login_required
@require_http_methods(['POST'])
def pushSubscribe(request):
    """บันทึก Web Push subscription ของอุปกรณ์ที่ผู้ใช้กดอนุญาตแจ้งเตือน

    เบราว์เซอร์เป็นคนสร้าง endpoint กับ key ให้ เราแค่เก็บไว้เพื่อส่ง push กลับไป
    ตอนแอปปิดอยู่

    ตั้ง last_pushed_count เป็นค่าปัจจุบันตั้งแต่ตอนสมัคร เพื่อไม่ให้รอบแรกของ
    งานตามเวลามองว่า "ตัวเลขเพิ่มขึ้นจาก 0" แล้วเด้งแจ้งเตือนใส่ผู้ใช้ทันที
    ทั้งที่ยังไม่มีอะไรใหม่เกิดขึ้นเลย
    """
    from stock.context_processors import companyVisibleTab

    try:
        data = json.loads(request.body.decode('utf-8'))
        endpoint = data['endpoint']
        keys = data['keys']
        p256dh = keys['p256dh']
        auth = keys['auth']
    except (ValueError, KeyError, TypeError, AttributeError):
        return JsonResponse({'ok': False, 'error': 'invalid payload'}, status=400)

    if not endpoint or len(endpoint) > 500:
        return JsonResponse({'ok': False, 'error': 'invalid endpoint'}, status=400)

    try:
        current_count = companyVisibleTab(request).get('global_notification_badge_count', 0)
    except Exception:
        current_count = 0

    # ผูก endpoint กับ user ปัจจุบันเสมอ -- ถ้าเครื่องเดียวถูกใช้ร่วมกันหลายคน
    # คนที่ล็อกอินล่าสุดคือคนที่ควรได้รับแจ้งเตือนของเครื่องนั้น
    PushSubscription.objects.update_or_create(
        endpoint=endpoint,
        defaults={
            'user': request.user,
            'p256dh': p256dh,
            'auth': auth,
            'user_agent': request.META.get('HTTP_USER_AGENT', '')[:500],
            'last_pushed_count': current_count,
        },
    )
    return JsonResponse({'ok': True})


@login_required
@require_http_methods(['POST'])
def pushUnsubscribe(request):
    """ลบ subscription ออกเมื่อผู้ใช้ปิดแจ้งเตือนหรือ logout"""
    try:
        data = json.loads(request.body.decode('utf-8'))
        endpoint = data['endpoint']
    except (ValueError, KeyError, TypeError, AttributeError):
        return JsonResponse({'ok': False, 'error': 'invalid payload'}, status=400)

    PushSubscription.objects.filter(endpoint=endpoint, user=request.user).delete()
    return JsonResponse({'ok': True})


@login_required
@require_http_methods(['POST'])
def pushPreference(request):
    """อ่านหรือตั้งค่าโหมด badge สดของอุปกรณ์เครื่องนี้

    รับ {"endpoint": ...} เพื่ออ่านค่าปัจจุบัน หรือ
    {"endpoint": ..., "frequent_badge": true/false} เพื่อเปลี่ยนค่า

    ระบุอุปกรณ์ด้วย endpoint เพราะผู้ใช้คนเดียวมีได้หลายเครื่อง และแต่ละเครื่อง
    ตั้งค่าแบนเนอร์ใน OS แยกกัน กรองด้วย user ด้วยเสมอ กันคนอื่นแก้เครื่องที่ไม่ใช่ของตัวเอง
    """
    try:
        data = json.loads(request.body.decode('utf-8'))
        endpoint = data['endpoint']
    except (ValueError, KeyError, TypeError, AttributeError):
        return JsonResponse({'ok': False, 'error': 'invalid payload'}, status=400)

    sub = PushSubscription.objects.filter(endpoint=endpoint, user=request.user).first()
    if sub is None:
        return JsonResponse({'ok': False, 'error': 'not subscribed'}, status=404)

    if 'frequent_badge' in data:
        value = data['frequent_badge']
        if not isinstance(value, bool):
            return JsonResponse({'ok': False, 'error': 'frequent_badge must be boolean'}, status=400)
        if sub.frequent_badge != value:
            sub.frequent_badge = value
            sub.save(update_fields=['frequent_badge', 'update'])

    return JsonResponse({'ok': True, 'frequent_badge': sub.frequent_badge})
