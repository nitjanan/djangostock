"""djangostock URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth.decorators import login_required
from django.urls import path, re_path
from django.views.static import serve as static_serve
from django.views.generic import RedirectView, TemplateView
from stock import views
from django.conf.urls.static import static
from django.conf import settings
from stock import views
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from rest_framework_simplejwt.views import(
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    # service worker ต้องเสิร์ฟจาก root เพื่อให้ scope ครอบทั้งเว็บ (เงื่อนไขของ PWA/App Badge)
    path('sw.js', TemplateView.as_view(template_name='sw.js', content_type='application/javascript'), name='service_worker'),
    # หน้าตรวจสอบเงื่อนไข App Badge บนเครื่องจริง (เปิดจากไอคอนบนหน้าจอโฮม)
    path('badge-debug/', TemplateView.as_view(template_name='badgeDebug.html'), name='badge_debug'),
    # หน้าตั้งค่าแจ้งเตือน ใช้ template เดียวกับหน้า diagnostic แต่ต้องล็อกอิน
    # เพราะสวิตช์ผูกกับ subscription ของผู้ใช้
    path('notification-settings/', login_required(TemplateView.as_view(template_name='badgeDebug.html')), name='notificationSettings'),
    path('',views.index,name="home"),
    path('category/<slug:category_slug>',views.index,name="product_by_category"), # category/fashion ส่งค่า slug ไปด้วยเพื่อกำหมวดหมู่สินค้า และตั้งชื่อเราท์ name = xxx
    path('product/<slug:category_slug>/<slug:product_slug>',views.productPage,name="productDetail"), # product/fashion/shoes
    path('cart/add/<int:product_id>',views.addCart,name="addCart"),
    path('cartdetail',views.cartdetail, name="cartdetail"),
    path('cart/remove/<int:product_id>',views.removeCart,name="removeCart"), #ลบ cart_item ต้องหา id cart และ  id cart_item
    
    path('account/create',views.signUpView,name="signUp"),
    path('account/login',views.signInView,name="signIn"),
    path('account/logout',views.signOutView,name="signOut"),

    path('reset_password/',
     auth_views.PasswordResetView.as_view(template_name="accounts/password_reset.html"),
     name="reset_password"),

    path('reset_password_sent/', 
        auth_views.PasswordResetDoneView.as_view(template_name="accounts/password_reset_sent.html"), 
        name="password_reset_done"),

    path('reset/<uidb64>/<token>/',
     auth_views.PasswordResetConfirmView.as_view(template_name="accounts/password_reset_form.html"), 
     name="password_reset_confirm"),

    path('reset_password_complete/', 
        auth_views.PasswordResetCompleteView.as_view(template_name="accounts/password_reset_done.html"), 
        name="password_reset_complete"),

    path('search/',views.search,name="search"),
    path('orderHistory/',views.orderHistory,name="orderHistory"),
    path('order/<int:order_id>',views.viewOrder,name="orderDetails"),
    path('cart/thankyou',views.thankyou,name="thankyou"),

    path('requisition/',views.requisition,name="requisition"),
    path('requisition/all/',views.requisitionAll,name="requisitionAll"),
    path('requisition/create',views.createRequisition,name="createRequisition"),
    path('requisition/remove/<int:id>',views.removeRequisition,name="removeRequisition"),
    path('requisition/edit/<int:id>',views.editRequisition,name="editRequisition"),
    path('requisition/show/<int:requisition_id>/<int:mode>',views.showRequisition,name="showRequisition"),

    path('requisitionItem/create/<int:requisition_id>',views.createRequisitionItem,name="createRequisitionItem"),
    path('requisitionItem/remove/<int:item_id>',views.removeRequisitionItem,name="removeRequisitionItem"),
    path('requisitionItem/edit/<int:item_id>',views.editRequisitionItem,name="editRequisitionItem"),
    path('requisitionItem/view/<int:requisition_id>',views.crudRequisitionItemView,name="crudRequisitionItemView"),
    #รวมกับหน้า editAll แล้ว: ลิงก์เดิมให้ไปหน้า editAll แทน
    path('requisitionItem/crud/<int:requisition_id>', login_required(RedirectView.as_view(pattern_name='editAllRequisition')), name='crud_ajax'),
    path('ajax/crud/create/<int:requisition_id>',  login_required(views.CreateCrudUser.as_view()), name='crud_ajax_create'),
    path('ajax/crud/update/<int:requisition_id>',  login_required(views.UpdateCrudUser.as_view()), name='crud_ajax_update'),
    path('ajax/crud/delete/',  views.DeleteCrudUser.as_view(), name='crud_ajax_delete'),
    path('requisitionItem/editAll/<int:requisition_id>', views.editAllRequisition, name='editAllRequisition'),

    path('purchaseRequisition/',views.viewPR,name="viewPR"),
    path('purchaseRequisition/prepare',views.preparePR,name="preparePR"),
    path('purchaseRequisition/create/<int:requisition_id>',views.createPR,name="createPR"),
    path('purchaseRequisition/remove/<int:pr_id>',views.removePR,name="removePR"),
    path('purchaseRequisition/edit/<int:pr_id>',views.editPR,name="editPR"),
    path('purchaseRequisition/create/CMorPO/<int:pr_id>',views.createCMorPO,name="createCMorPO"),
    path('purchaseRequisition/show/<int:pr_id>/<int:mode>',views.showPR,name="showPR"),
    path('purchaseRequisition/reApprove/<int:pr_id>',views.reApprovePR,name="reApprovePR"),
    path('purchaseRequisition/requestReApprove/<int:pr_id>',views.requestPRReApprove,name="requestPRReApprove"),
    path('purchaseRequisition/close/<int:pr_id>',views.closePR,name="closePR"),
    path('purchaseRequisition/reBuy/<int:pr_id>',views.reBuyPR,name="reBuyPR"),

    path('invoice/cu/<int:rq_id>',views.CUInvoiceAndItem,name="CUInvoiceAndItem"),

    path('purchaseRequisitionApprove/',views.viewPRApprove,name="viewPRApprove"),
    path('purchaseRequisitionApprove/edit/<int:pr_id>/<str:isFromHome>',views.editPRApprove,name="editPRApprove"),

    path('purchaseOrder/',views.viewPO,name="viewPO"),
    path('purchaseOrder/prepare',views.preparePO,name="preparePO"),
    path('purchaseOrder/create',views.createPO,name="createPO"),
    path('purchaseOrder/createFromComparePrice/<int:cp_id>',views.createPOFromComparisonPrice,name="createPOFromComparisonPrice"),
    path('purchaseOrder/edit/<int:po_id>',views.editPO,name="editPO"),
    path('purchaseOrder/editPOFromPR/<int:po_id>',views.editPOFromPR,name="editPOFromPR"),
    path('purchaseOrder/editPOFromComparison/<int:po_id>',views.editPOFromComparison,name="editPOFromComparison"),
    path('purchaseOrder/remove/<int:po_id>',views.removePO,name="removePO"),
    path('purchaseOrder/show/<int:po_id>/<int:mode>',views.showPO,name="showPO"),

    path('purchaseOrderItem/create/<int:po_id>',views.createPOItem,name="createPOItem"),
    path('purchaseOrderItem/edit/<int:po_id>/<str:isFromPR>/<str:isReApprove>',views.editPOItem,name="editPOItem"),
    path('purchaseOrder/requestReApprove/<int:po_id>',views.requestPOReApprove,name="requestPOReApprove"),
    path('purchaseOrder/pullFromComparison/<int:po_id>',views.pullPOFromComparisonPrice,name="pullPOFromComparisonPrice"),
    path('purchaseOrderItem/createFromComparisonPrice/<int:po_id>',views.createPOItemFromComparisonPrice,name="createPOItemFromComparisonPrice"),

    path('purchaseOrderApprove/',views.viewPOApprove,name="viewPOApprove"),
    path('purchaseOrderApprove/edit/<int:po_id>/<str:isFromHome>',views.editPOApprove,name="editPOApprove"),

    path('comparePricePO/',views.viewComparePricePO,name="viewComparePricePO"),
    path('comparePricePO/prepare',views.prepareComparePricePO,name="prepareComparePricePO"),
    path('comparePricePO/create',views.createComparePricePO,name="createComparePricePO"),
    path('comparePricePO/edit/<int:cp_id>',views.editComparePricePO,name="editComparePricePO"),
    path('comparePricePO/remove/<int:cp_id>',views.removeComparePricePO,name="removeComparePricePO"),
    path('comparePricePO/print/<int:cp_id>',views.printComparePricePO,name="printComparePricePO"),
    path('comparePricePO/show/<int:cp_id>/<int:mode>',views.showComparePricePO,name="showComparePricePO"),

    path('comparePricePOItem/create/<int:cp_id>/<str:isReApprove>',views.createComparePricePOItem,name="createComparePricePOItem"),
    path('comparePricePO/requestReApprove/<int:cp_id>',views.requestCPReApprove,name="requestCPReApprove"),
    path('comparePricePOItem/edit/<int:cp_id>/<int:cpd_id>',views.editComparePricePOItem,name="editComparePricePOItem"),
    path('comparePricePOItem/editFromPR/<int:cp_id>/<int:cpd_id>',views.editComparePricePOItemFromPR,name="editComparePricePOItemFromPR"),
    path('comparePriceDistributor/remove/<int:cp_id>/<int:cpd_id>',views.removeComparePriceDistributor,name="removeComparePriceDistributor"),

    path('comparePricePOApprove/',views.viewCPApprove,name="viewCPApprove"),
    path('comparePricePOApprove/print/<int:cp_id>/<str:isFromHome>',views.printCPApprove,name="printCPApprove"),

    path('searchItemExpress', views.searchItemExpress, name="searchItemExpress"),
    path('setSessionCompany', views.setSessionCompany, name="setSessionCompany"),
    path('searchDataDistributor', views.searchDataDistributor, name="searchDataDistributor"),
    path('searchExaminerAndApproverUser', views.searchExaminerAndApproverUser, name="searchExaminerAndApproverUser"),
    path('setDataDistributor', views.setDataDistributor, name="setDataDistributor"),
    path('searchLastPoItem', views.searchLastPoItem, name="searchLastPoItem"),
    path('getRateDistributor', views.getRateDistributor, name="getRateDistributor"),
    path('searchRepairType', views.searchRepairType, name="searchRepairType"),
    path('searchExpenseDept', views.searchExpenseDept, name="searchExpenseDept"),
    path('setDataProductExpress', views.setDataProductExpress, name="setDataProductExpress"),

    path('receive/',views.viewReceive,name="viewReceive"),
    path('receive/create',views.createReceive,name="createReceive"),
    path('receive/remove/<int:rc_id>',views.removeReceive,name="removeReceive"),
    path('receive/show/<int:rc_id>',views.showReceive,name="showReceive"),
    path('receive/upload', views.uploadReceive,name="uploadReceive"),
    path('receive/confirmUpload', views.confirmUpload,name="confirmUpload"),

    path('receive/auto/upload', views.autoUploadeRecive,name="autoUploadeRecive"),
    path('receive/uploade_receive_3am', views.uploade_receive_3am,name="uploade_receive_3am"),

    path('receiveItem/edit/<int:rc_id>',views.editReceiveItem,name="editReceiveItem"),

    path('export/', views.export ,name="export"),

    path('history/requisition/',views.viewRequisitionHistory,name="viewRequisitionHistory"),
    path('history/maintenance/',views.viewMAHistory,name="viewMAHistory"),
    path('history/purchaseRequisition/',views.viewPRHistory,name="viewPRHistory"),
    path('history/purchaseOrder/',views.viewPOHistory,name="viewPOHistory"),
    path('history/comparePricePO/',views.viewComparePricePOHistory,name="viewComparePricePOHistory"),

    path('report/requisition/export/excel', views.exportExcelRQ, name='exportExcelRQ'),

    path('history/incomplete/requisition/',views.viewRequisitionHistoryIncomplete,name="viewRequisitionHistoryIncomplete"),
    path('history/incomplete/purchaseRequisition/',views.viewPRHistoryIncomplete,name="viewPRHistoryIncomplete"),
    path('history/incomplete/purchaseOrder/',views.viewPOHistoryIncomplete,name="viewPOHistoryIncomplete"),
    path('history/incomplete/comparePricePO/',views.viewComparePricePOHistoryIncomplete,name="viewComparePricePOHistoryIncomplete"),

    path('autocompalteDistributor/',views.autocompalteDistributor,name="autocompalteDistributor"),

    path('report/purchaseOrder/',views.viewPOReport,name="viewPOReport"),
    path('report/purchaseOrder/export/excel', views.exportExcelPO, name='exportExcelPO'),
    path('report/purchaseOrder/item',views.viewPOItemReport,name="viewPOItemReport"),
    path('report/all/details/', views.viewAllDetailsReport, name='viewAllDetailsReport'),
    path('report/all/details/export/', views.viewAllDetailsReportExport, name='viewAllDetailsReportExport'),
    path('report/RateDistributor/',views.viewRateDistributorReport,name="viewRateDistributorReport"),
    path('report/carLogBook/',views.viewCLReport,name="viewCLReport"),
    path('report/purchaseOrder/approve/export/excel', views.exportExcelApprovePO, name='exportExcelApprovePO'),

    path('report/vendor/', views.venderReport, name="viewVendorReport"),
    path('report/vendor/<int:pages>', views.venderReport , name="viewVendorReport_pages"),
    path('report/vendor/export/excel', views.exportExcelVendor, name="exportExcelVendor"),
    path('report/vendor/external/', views.externalVendorReport, name="viewExternalVendorReport"),
    path('report/vendor/external/export/excel', views.exportExcelExternalVendor, name="exportExcelExternalVendor"),
    path('report/vendor/candidate/', views.distributorCandidateList, name="distributorCandidateList"),
    path('report/vendor/approve/', views.distributorApproveList, name="distributorApproveList"),
    path('report/vendor/approve/<int:pk>/', views.distributorApproveDetail, name="distributorApproveDetail"),
    path('report/vendor/rules/', views.distributorRuleList, name="distributorRuleList"),
    path('report/vendor/rules/add', views.distributorRuleCreate, name="distributorRuleCreate"),
    path('report/vendor/rules/<int:pk>/edit', views.distributorRuleEdit, name="distributorRuleEdit"),
    path('report/vendor/rules/<int:pk>/toggle', views.distributorRuleToggle, name="distributorRuleToggle"),
    path('report/vendor/rules/<int:pk>/move/<str:direction>', views.distributorRuleMove, name="distributorRuleMove"),
    path('report/vendor/rules/<int:pk>/delete', views.distributorRuleDelete, name="distributorRuleDelete"),
    path('report/vendor/candidate/propose', views.proposeDistributorCandidate, name="proposeDistributorCandidate"),
    path('report/vendor/candidate/new', views.distributorCandidateNew, name="distributorCandidateNew"),
    path('report/vendor/candidate/new/check', views.distributorCandidateCheck, name="distributorCandidateNewCheck"),
    path('report/vendor/candidate/similar', views.distributorCandidateSimilar, name="distributorCandidateSimilar"),
    path('report/vendor/candidate/<int:pk>/', views.distributorCandidateDetail, name="distributorCandidateDetail"),
    path('report/vendor/candidate/<int:pk>/form', views.distributorCandidateForm, name="distributorCandidateForm"),
    path('report/vendor/candidate/<int:pk>/check', views.distributorCandidateCheck, name="distributorCandidateCheck"),
    path('report/vendor/candidate/<int:pk>/reopen', views.distributorCandidateReopen, name="distributorCandidateReopen"),
    path('report/vendor/candidate/<int:pk>/print', views.distributorCandidatePrint, name="distributorCandidatePrint"),
    path('report/vendor/candidate/<int:pk>/approve', views.approveDistributorCandidate, name="approveDistributorCandidate"),
    path('report/vendor/candidate/<int:pk>/reject', views.rejectDistributorCandidate, name="rejectDistributorCandidate"),

    path('report/purchaseOrderToExpress/export/excel', views.exportExcelPOToExpress, name='exportExcelPOToExpress'),
    path('report/invoiceToExpress/export/excel', views.exportExcelIVToExpress, name='exportExcelIVToExpress'),

    path('rateDistributor/show/<str:pk>',views.showRateDistributor,name="showRateDistributor"),
    path('rateDistributor/export/excel',views.exportToExcelRateDistributor,name="exportToExcelRateDistributor"),

    path('report/purchaseOrderItem/export/excel/by/value', views.exportExcelSummaryByProductValue, name='exportExcelSummaryByProductValue'),
    path('report/purchaseOrderItem/export/excel/by/frequently', views.exportExcelSummaryByProductFrequently, name='exportExcelSummaryByProductFrequently'),
    path('report/purchaseOrderItem/export/excel/by/distributor/frequently', views.exportExcelSummaryByDistributorFrequently, name='exportExcelSummaryByDistributorFrequently'),

    path('report/purchaseOrderItem/export/excel/by/expense', views.exportExcelByExpense, name='exportExcelByExpense'),

    path('invoice/',views.viewInvoice,name="viewInvoice"),
    path('invoice/show/<int:iv_id>/<int:mode>',views.showInvoice,name="showInvoice"),
    path('invoice/remove/<int:iv_id>',views.removeInvoice,name="removeInvoice"),


    path('ex/invoice/old',views.viewExInvoice_old,name="viewExInvoice_old"),
    path('report/invoice/export/excel/by/expense', views.exportExcelByIVExpense, name='exportExcelByIVExpense'),
    path('report/invoice/export/excel/by/registration/repair', views.exportToExcelRegistrationAndRepair, name='exportToExcelRegistrationAndRepair'),
    path('report/invoice/export/excel/expenses/by/registration', views.exportToExcelAllExpensesRegistration, name='exportToExcelAllExpensesRegistration'),
    path('updateInvoiceFromExpress/',views.updateInvoiceFromExpress,name="updateInvoiceFromExpress"),


    path('ex/invoice/',views.viewExInvoice,name="viewExInvoice"),
    path('ex/oil/invoice',views.viewExOiInvoice,name="viewExOiInvoice"),
    path('ex/soc/',views.viewExSOC,name="viewExSOC"),
    path('ex/oil/soc/',views.viewExOiSOC,name="viewExOiSOC"),
    path('ex/export/excel/all',views.exportExcelExAll,name="exportExcelExAll"),

    path('car-search/', views.car_search, name='car_search'),
    path('product-search/', views.product_search, name='product_search'),

    path('login/api/', views.LoginApiView.as_view(), name="login_api"),
    path('signup/api/', views.SignUpApiView.as_view(), name="signup_api"),

    path('jwt/create/', TokenObtainPairView.as_view(), name="jwt_create"),
    path('jwt/refresh/', TokenRefreshView.as_view(), name="token_refresh"),
    path('jwt/verify/', TokenVerifyView.as_view(), name="token_verify"),

    path('po/api/',views.apiOverviewPO,name="apiOverviewPO"),
    path('po/api/detail/<str:ref_no>/',views.detailPO,name="detailPO"),
    path('po/items/api/detail/<str:ref_no>/',views.detailPOItems,name="detailPOItems"),
    path('po/product/api/detail/<str:ref_no>/<str:prod_id>',views.detailPOProductItems,name="detailPOProductItems"),
    
    path('po/api/all/between/<str:start_date>/<str:end_date>/',views.allPO,name="allPO"),
    path('po/items/api/all/between/<str:start_date>/<str:end_date>/',views.allPOItems,name="allPOItems"),

    path('export/products/', views.export_products, name='export_products'),
    path('products/create_qr_code/', views.create_qr_code, name='create_qr_code'),

    path("api/maintenance_appsheet/", views.maintenance_appsheet, name="maintenance_appsheet"),
    path("api/maintenance_appsheet/update/", views.update_maintenance_appsheet, name="update_maintenance_appsheet"),

    path('maintenance/',views.viewMA,name="viewMA"),
    path('maintenance/show/<int:ma_id>/<int:mode>',views.showMA,name="showMA"),
    path('maintenance/edit/<int:ma_id>',views.editMA,name="editMA"),
    path('maintenance/cancel/<int:ma_id>',views.cancelMA,name="cancelMA"),
    path('maintenance/create/',views.createMA,name="createMA"),

    path('maintenanceApprove',views.viewMAApprove,name="viewMAApprove"),
    path('maintenanceApprove/edit/<int:ma_id>/<int:mode>',views.editMAApprove,name="editMAApprove"),

    path('autocompalte_maintenance/',views.autocompalte_maintenance,name="autocompalte_maintenance"),
    path('searchDataMaintenance', views.searchDataMaintenance, name="searchDataMaintenance"),

    path("api/carLogBook_appsheet/", views.carLogBook_appsheet, name="carLogBook_appsheet"),
    path("api/roi_carLogBook_appsheet/", views.roi_carLogBook_appsheet, name="roi_carLogBook_appsheet"),
    path('carLogBook/',views.viewCL,name="viewCL"),
    path('carLogBook/excel/daily',views.excelDailyCL,name="excelDailyCL"),
    path('carLogBook/create/',views.createCL,name="createCL"),
    path('carLogBook/edit/<int:cl_id>',views.editCL,name="editCL"),
    path('carLogBook/cancel/<int:cl_id>',views.cancelCL,name="cancelCL"),
    path('carLogBook/mobile/',views.viewCLMB,name="viewCLMB"),

    path('carLogBook/roi/create/',views.createCLRoi,name="createCLRoi"),
    path('carLogBook/roi/edit/<int:cl_id>',views.editCLRoi,name="editCLRoi"),
    path('job_car_dep_autocomplete/',views.job_car_dep_autocomplete,name="job_car_dep_autocomplete"),
    path('searchExpenseDeptByJob/',views.searchExpenseDeptByJob,name="searchExpenseDeptByJob"),
    path('searchJobByCarDep/',views.searchJobByCarDep,name="searchJobByCarDep"),
    path('excelExpensesByCarLog/',views.excelExpensesByCarLog,name="excelExpensesByCarLog"),

    path("mobileMenu/", views.mobileMenu, name="mobileMenu"),

    # ให้หน้าเว็บ poll ตัวเลขแจ้งเตือนล่าสุดโดยไม่ต้องรีโหลดหน้า
    path('api/notification-badge/', views.notificationBadgeCount, name='notificationBadgeCount'),
    path('api/push/subscribe/', views.pushSubscribe, name='pushSubscribe'),
    path('api/push/unsubscribe/', views.pushUnsubscribe, name='pushUnsubscribe'),
    path('api/push/preference/', views.pushPreference, name='pushPreference'),

    path('car/api/',views.apiOverviewCar,name="apiOverviewCar"),
    path('car/api/all/',views.allCar,name="allCar"),

    path('driver/car/api/',views.apiOverviewDriverAndCar,name="apiOverviewDriverAndCar"),
    path('driver/car/api/all/',views.allDriverAndCar,name="allDriverAndCar"),

    path('baseCarDepartment/api/all/',views.allBaseCarDepartment,name="allBaseCarDepartment"),

    path('searchPmRound/',views.searchPmRound,name="searchPmRound"),
    path('carLatestMile/',views.carLatestMile,name="carLatestMile"),

    path('dashboard/app/api/',views.apiOverviewDashboardAPP,name="apiOverviewDashboardAPP"),

    path('exp/basecartype/api/',views.apiExpBaseCarType,name="apiExpBaseCarType"),
    path('exp/basemachinegroup/api/',views.apiExpBaseMachineGroup,name="apiExpBaseMachineGroup"),
    path('exp/baserepairtype/api/',views.apiExpBaseRepairType,name="apiExpBaseRepairType"),
    path('exp/basecardepartment/api/',views.apiExpBaseCarDepartment,name="apiExpBaseCarDepartment"),
    path('exp/basecar/api/',views.apiExpBaseCar,name="apiExpBaseCar"),

    path('exp/repair/api/between/<str:start_date>/<str:end_date>/<str:comp>/<int:car_dep>/',views.apiExpRepair,name="apiExpRepair"),
    path('all/exp/repair/api/between/<str:start_date>/<str:end_date>/',views.getapiExpRepairAll,name="getapiExpRepairAll"),
    path('all/maintenance/api/between/<str:start_date>/<str:end_date>/',views.getapiMaintenanceAll,name="getapiMaintenanceAll"),
    path('all/maintenance/api/process/<str:start_date>/<str:end_date>/',views.getapiMaintenanceProcess,name="getapiMaintenanceProcess"),

    path('exp/cartype/api/between/<str:start_date>/<str:end_date>/<str:comp>/<int:car_dep>/',views.apiExpCarType,name="apiExpCarType"),
    
    path('exp/by/month/api/between/<str:start_date>/<str:end_date>/<str:comp>/<int:car_dep>/',views.apiExpByMonth,name="apiExpByMonth"),
    path('all/exp/by/month/api/between/<str:start_date>/<str:end_date>/',views.getapiExpWorkByMonthAll,name="getapiExpWorkByMonthAll"),

    path('exp/oil/by/month/api/between/<str:start_date>/<str:end_date>/<str:comp>/<int:car_dep>/',views.apiExpOilByMonth,name="apiExpOilByMonth"),
    path('all/exp/oil/by/month/api/between/<str:start_date>/<str:end_date>/',views.getapiExpOilByMonthAll,name="getapiExpOilByMonthAll"),

    path('exp/work/by/month/api/between/<str:start_date>/<str:end_date>/<str:comp>/<int:car_dep>/',views.apiExpWorkByMonth,name="apiExpWorkByMonth"),

    path('car/department/api/between/<str:start_date>/<str:end_date>/<str:comp>/<int:car_dep>/',views.apiCarByDepartment,name="apiCarByDepartment"),
    path('all/car/department/api/between/<str:start_date>/<str:end_date>/',views.getapiCarByDepartmentAll,name="getapiCarByDepartmentAll"),
    path('all/exp/repair/docs/api/between/<str:start_date>/<str:end_date>/',views.getapiExpRepairDocsAll,name="getapiExpRepairDocsAll"),
    path('all/exp/issue/summary/api/between/<str:start_date>/<str:end_date>/',views.getapiExpIssueSummaryAll,name="getapiExpIssueSummaryAll"),
    path('all/exp/issue/lines/api/between/<str:start_date>/<str:end_date>/',views.getapiExpIssueLinesAll,name="getapiExpIssueLinesAll"),
    path('all/exp/unmatched/api/between/<str:start_date>/<str:end_date>/',views.getapiExpUnmatchedAll,name="getapiExpUnmatchedAll"),
    path('all/carlog/jobs/api/between/<str:start_date>/<str:end_date>/',views.getapiCarlogJobsAll,name="getapiCarlogJobsAll"),
    path('all/carlog/last/mile/api/',views.getapiCarlogLastMileAll,name="getapiCarlogLastMileAll"),
    path('all/po/spend/summary/api/between/<str:start_date>/<str:end_date>/',views.getapiPoSpendSummaryAll,name="getapiPoSpendSummaryAll"),
    path('poSpend/categoryMap/',views.poSpendCategoryMap,name="poSpendCategoryMap"),
    path('poSpend/oilPrice/',views.poSpendOilPrice,name="poSpendOilPrice"),
    path('test/google/view/<str:lat>/<str:lng>/' , views.test_google_view ,name="google_view"),
    path('test/osm/view/<str:lat>/<str:lng>/' , views.test_osm_view ,name="osm_view"),
    path('test/tomtom/view/<str:lat>/<str:lng>/' , views.test_tomtom_view ,name="tomtom_view"),
]

# /media/ ต้องเสิร์ฟได้เสมอ ไม่ใช่เฉพาะตอน DEBUG
# เพราะ site.webmanifest และไอคอน PWA อยู่ใต้ /media/ ถ้า 404 จะติดตั้ง PWA ไม่ได้
# และ App Badge ก็ใช้ไม่ได้ตามไปด้วย
# ใน production ที่มี Caddy อยู่หน้า Caddy จะรับ /media/ ไปก่อน เส้นทางนี้เป็นตัวสำรอง
urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', static_serve, {'document_root': settings.MEDIA_ROOT}),
]

if settings.DEBUG :
    #/static/
    urlpatterns+=static(settings.STATIC_URL,document_root=settings.STATIC_ROOT)
