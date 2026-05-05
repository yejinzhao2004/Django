import json
from datetime import datetime

from django.http import JsonResponse
from django.views import View

from house.models import SysHouseInformation, SysHouseInformationSerializer, SysLandlordHouse, SysOrder, \
    SysReportedHouse, SysReportedHouseSerializer, SysReservation, SysReservationSerializer
from role.models import SysUserRole, SysRole
from user.models import SysUser, SysUserSerializer
from utils.order_service import OrderService


# Create your views here.

class GetUserList(View):
    def post(self, request):
        try:
            all_users = SysUser.objects.all()
            all_users = sorted(all_users, reverse=True)
            users = []
            for user in all_users:
                user_id = user.id
                obj_role = SysUserRole.objects.filter(user_id=user_id).first()
                role_id = obj_role.role_id
                role_name = SysRole.objects.get(id=role_id).name
                user_data = SysUserSerializer(user).data
                user_data['role_name'] = role_name

                users.append(user_data)

            return JsonResponse({
                'code': 200,
                'data': users
            })
        except Exception as e:
            print(e)
            return JsonResponse({
                'code': 500,
                'errorInfo': '服务器错误'
            })


class UpdateUserStatus(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            user_id = data.get('user_id')
            status = data.get('status')
            obj_user = SysUser.objects.get(id=user_id)
            obj_user.status = status
            obj_user.save(update_fields=['status'])
            return JsonResponse({
                'code': 200,
                'info': '状态更新成功',
            })
        except Exception as e:
            print(e)


class AdminGetHouseList(View):
    def post(self, request):
        try:
            obj_houses = SysHouseInformation.objects.all()
            sorted_list = sorted(obj_houses, reverse=True)
            house_list = []
            for house in sorted_list:
                house_id = house.id
                obj = SysLandlordHouse.objects.filter(house_id=house_id).first()
                landlord_id = obj.landlord_id
                landlord_obj = SysUser.objects.get(id=landlord_id)
                landlord_name = landlord_obj.username
                landlord_phone_number = landlord_obj.phone_number
                house_data = SysHouseInformationSerializer(house).data
                house_data['landlord_name'] = landlord_name
                house_data['landlord_phone_number'] = landlord_phone_number
                house_list.append(house_data)
            return JsonResponse({
                'code': 200,
                'data': house_list
            })
        except Exception as e:
            print(e)


class AuditHouse(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            house_id = data.get('house_id')
            status = data.get('status')
            reject_reason = data.get('reject_reason')
            obj_house = SysHouseInformation.objects.get(id=house_id)
            obj_house.status = status
            obj_house.reject_reason = reject_reason
            obj_house.save()
            return JsonResponse({
                'code': 200,
                'info': '审核成功',
            })
        except Exception as e:
            print(e)


class GetOrderList(View):
    def post(self, request):
        try:
            all_orders = SysOrder.objects.all()
            serialize_data = OrderService.process_orders_list(all_orders)
            return JsonResponse({
                'code': 200,
                'data': serialize_data
            })
        except Exception as e:
            print(e)


class AdminGetReportedHouse(View):
    def post(self, request):
        try:
            all_houses = SysReportedHouse.objects.all()
            sorted_list = sorted(all_houses, reverse=True)
            house_list = []
            for house in sorted_list:
                reporter_id = house.reporter_id
                reporter_obj = SysUser.objects.get(id=reporter_id)
                reporter_name = reporter_obj.username
                house_data = SysReportedHouseSerializer(house).data
                house_data['reporter_name'] = reporter_name
                house_list.append(house_data)
            return JsonResponse({
                'code': 200,
                'data': house_list
            })
        except Exception as e:
            print(e)


class AdminSetReportedHouse(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            report_id = data.get('report_id')
            status = data.get('status')
            obj_house = SysReportedHouse.objects.get(id=report_id)
            if status == "已处理":
                reason = data.get('reason')
                obj_house.result = reason
            obj_house.status = status
            obj_house.save()
            return JsonResponse({'code': 200})
        except Exception as e:
            print(e)


class AdminGetReservationList(View):
    def post(self, request):
        try:
            all_reservations = SysReservation.objects.all()
            sorted_list = sorted(all_reservations, reverse=True)
            reservation_list = []
            for reservation in sorted_list:
                renter_id = reservation.renter_id
                renter_obj = SysUser.objects.get(id=renter_id)
                renter_name = renter_obj.username
                house_id = reservation.house_id
                house_obj = SysHouseInformation.objects.get(id=house_id)
                house_number = house_obj.house_number
                landlord_id = reservation.landlord_id
                landlord_obj = SysUser.objects.get(id=landlord_id)
                landlord_name = landlord_obj.username
                reservation_data = SysReservationSerializer(reservation).data
                reservation_data.update({
                    'renter_name': renter_name,
                    'house_number': house_number,
                    'landlord_name': landlord_name
                })
                reservation_list.append(reservation_data)
            return JsonResponse({
                'code': 200,
                'data': reservation_list
            })
        except Exception as e:
            print(e)


class GetDataLine(View):
    def post(self, request):
        try:
            user_count = SysUser.objects.all().count() - 1
            house_count = SysHouseInformation.objects.all().count()
            renting_order_count = SysOrder.objects.filter(status='租赁中').count()
            pending_house_count = SysHouseInformation.objects.filter(status='待审核').count()
            pending_report_count = SysReportedHouse.objects.filter(status='待处理').count()
            # create_time__gte=datetime.now().date()创建时间大于等于当前日期，date()只获取日期则就是把time设置为00:00:00，即为当天
            today_order_count = SysOrder.objects.filter(create_time__gte=datetime.now().date()).count()
            result_data_line = {
                'user_count': user_count,
                'house_count': house_count,
                'renting_order_count': renting_order_count,
                'pending_house_count': pending_house_count,
                'pending_report_count': pending_report_count,
                'today_order_count': today_order_count
            }
            return JsonResponse({'code': 200, 'data': result_data_line})
        except Exception as e:
            print(e)
            return JsonResponse({
                'code': 500,
                'errorInfo': '服务器错误'
            })
