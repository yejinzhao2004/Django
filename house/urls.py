from django.urls import path

from admin.views import AuditHouse
from house.views import HouseUploadView, DeleteHouseView, HousePublishView, HouseOfflineView, \
    SetRenterCollectView, DelRenterCollectView, GetRenterCollectView, SetReservationView, SetReportedHouseView, \
    GetReportedHouseView, GetVacantHouseView, RenterGetReservationView, LandlordGetReservationView, \
    ConfirmReservationView, CancelReservationView, GetLandlordNameView, SetOrderView, GetOrderView, CancelOrderView, \
    ConfirmOrderView, DeleteOrderView, EndReservationView, DelReservationView, DelReportedHouseView

urlpatterns = [
    path('HouseUpload', HouseUploadView.as_view(), name='HouseUpload'),
    path('DeleteHouse', DeleteHouseView.as_view(), name='DeleteHouse'),
    path('HousePublish', HousePublishView.as_view(), name='HousePublish'),
    path('HouseOffline', HouseOfflineView.as_view(), name='HouseOffline'),
    path('GetVacantHouse', GetVacantHouseView.as_view(), name='GetVacantHouse'),
    path('SetRenterCollect', SetRenterCollectView.as_view(), name='SetRenterCollect'),
    path('DelRenterCollect', DelRenterCollectView.as_view(), name='DelRenterCollect'),
    path('GetRenterCollect', GetRenterCollectView.as_view(), name='GetRenterCollect'),
    path('SetReservation', SetReservationView.as_view(), name='SetReservation'),
    path('RenterGetReservation', RenterGetReservationView.as_view(), name='RenterGetReservation'),
    path('LandlordGetReservation', LandlordGetReservationView.as_view(), name='LandlordGetReservation'),
    path('SetReportedHouse', SetReportedHouseView.as_view(), name='SetReportedHouse'),
    path('GetReportedHouse', GetReportedHouseView.as_view(), name='GetReportedHouse'),
    path('DelReportedHouse', DelReportedHouseView.as_view(), name='DelReportedHouse'),
    path('ConfirmReservation', ConfirmReservationView.as_view(), name='ConfirmReservation'),
    path('CancelReservation', CancelReservationView.as_view(), name='CancelReservation'),
    path('EndReservation', EndReservationView.as_view(), name='EndReservation'),
    path('DelReservation', DelReservationView.as_view(), name='DelReservation'),
    path('GetLandlordName', GetLandlordNameView.as_view(), name='GetLandlordName'),
    path('SetOrder', SetOrderView.as_view(), name='SetOrder'),
    path('GetOrder', GetOrderView.as_view(), name='GetOrder'),
    path('CancelOrder', CancelOrderView.as_view(), name='CancelOrder'),
    path('ConfirmOrder', ConfirmOrderView.as_view(), name='ConfirmOrder'),
    path('DeleteOrder', DeleteOrderView.as_view(), name='DeleteOrder'),
    path('AuditHouse', AuditHouse.as_view(), name='AuditHouse')
]
