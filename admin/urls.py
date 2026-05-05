from django.urls import path

from admin.views import GetUserList, UpdateUserStatus, AdminGetHouseList, AuditHouse, GetOrderList, \
    AdminGetReportedHouse, AdminSetReportedHouse, AdminGetReservationList, GetDataLine

urlpatterns = [
    path('GetUserList', GetUserList.as_view(), name='GetUserList'),
    path('UpdateUserStatus', UpdateUserStatus.as_view(), name='UpdateUserStatus'),
    path('AdminGetHouseList', AdminGetHouseList.as_view(), name='AdminGetHouseList'),
    path('AuditHouse', AuditHouse.as_view(), name='AuditHouse'),
    path('GetOrderList', GetOrderList.as_view(), name='GetOrderList'),
    path('AdminGetReportedHouse', AdminGetReportedHouse.as_view(), name='AdminGetReportedHouse'),
    path('AdminSetReportedHouse', AdminSetReportedHouse.as_view(), name='AdminSetReportedHouse'),
    path('AdminGetReservationList', AdminGetReservationList.as_view(), name='AdminGetReservationList'),
    path('GetDataLine', GetDataLine.as_view(), name='GetDataLine')
]
