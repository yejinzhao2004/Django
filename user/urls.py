from django.urls import path

from user.views import LoginView, SaveView, PwdView, AvatarView, ImageView, RegisterView, \
    DeleteImageView, GetUserInfo, GetHouseList, GetBalance, PayDeposit, MoveOut, Payment, LeaseRenewal, \
    ConfirmEndTheOrder

urlpatterns = [

    path('Login', LoginView.as_view(), name='Login'),
    path('Save', SaveView.as_view(), name='Save'),
    path('UpdateUserPwd', PwdView.as_view(), name='UpdateUserPwd'),
    path('UpdateAvatar', AvatarView.as_view(), name='UpdateAvatar'),
    path('UploadImage', ImageView.as_view(), name='UploadImage'),
    path('DeleteImage', DeleteImageView.as_view(), name='DeleteImage'),
    path('Register', RegisterView.as_view(), name='Register'),
    path('GetUserInfo', GetUserInfo.as_view(), name='GetUserInfo'),
    path('GetHouseList', GetHouseList.as_view(), name='GetHouseList'),
    path('GetBalance', GetBalance.as_view(), name='GetBalance'),
    path('PayDeposit', PayDeposit.as_view(), name='PayDeposit'),
    path('MoveOut', MoveOut.as_view(), name='MoveOut'),
    path('Payment', Payment.as_view(), name='Payment'),
    path('LeaseRenewal', LeaseRenewal.as_view(), name='LeaseRenewal'),
    path('ConfirmEndTheOrder', ConfirmEndTheOrder.as_view(), name='ConfirmEndTheOrder')
]
