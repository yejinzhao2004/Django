import json
from datetime import datetime, timedelta

from django.http import JsonResponse
from django.views import View

from house.models import SysHouseInformation, SysHouseInformationSerializer, SysLandlordHouse, SysRenterCollect, \
    SysReservation, SysReportedHouse, SysReportedHouseSerializer, SysReservationSerializer, SysOrderSerializer, SysOrder
from user.models import SysUser


class HouseUploadView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            landlord_id = data.get('landlord_id')
            data['status'] = "待审核"  # 设置状态
            data['renter_id'] = None
            # 使用序列化器验证数据
            serializer = SysHouseInformationSerializer(data=data)

            if serializer.is_valid():  # 先验证
                # 保存并获取对象
                # obj_house是一个SysHouseInformation模型对象
                obj_house = serializer.save()
                # 建立房东-房源关联
                house_id = obj_house.id
                landlord_house = SysLandlordHouse(landlord_id=landlord_id, house_id=house_id)
                landlord_house.save()

                return JsonResponse({
                    'code': 200,
                    'info': '房源审核上传成功',
                    'houseData': serializer.data  # 返回序列化后的数据
                })
            else:
                # 验证失败，返回错误信息
                return JsonResponse({
                    'code': 400,
                    'errorInfo': '请勿重复上传相同的房源!'
                })

        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '房源审核上传失败!'})


class DeleteHouseView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            house_id = data.get('id')
            landlord_house = SysLandlordHouse.objects.get(house_id=house_id)
            landlord_house.delete()
            house_info = SysHouseInformation.objects.get(id=house_id)
            house_info.delete()
            return JsonResponse({'code': 200, 'info': '房源删除成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': "房源删除失败"})


class HousePublishView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            house_id = data.get('id')
            house_info = SysHouseInformation.objects.get(id=house_id)
            house_info.status = "空闲中"
            house_info.save()
            return JsonResponse({'code': 200, 'info': "房源发布成功"})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '房源发布失败'})


class HouseOfflineView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            house_id = data.get('id')
            house_info = SysHouseInformation.objects.get(id=house_id)
            house_info.status = "已下架"
            house_info.save()
            return JsonResponse({'code': 200, 'info': "房源下架成功"})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '房源下架失败'})


class GetVacantHouseView(View):
    def post(self, request):
        try:
            vacant_houses = SysHouseInformation.objects.filter(status='空闲中')
            serializer_house_list = list()
            sorted_house_list = sorted(vacant_houses, reverse=True)
            for sysHouse in sorted_house_list:
                house_id = sysHouse.id
                landlord_id = SysLandlordHouse.objects.get(house_id=house_id).landlord_id
                landlord_obj = SysUser.objects.get(id=landlord_id)
                landlord_name = landlord_obj.username
                landlord_phone_number = landlord_obj.phone_number
                house_data = SysHouseInformationSerializer(sysHouse).data
                house_data['landlord_name'] = landlord_name
                house_data['landlord_phone_number'] = landlord_phone_number
                serializer_house_list.append(house_data)
            return JsonResponse({'code': 200, 'data': serializer_house_list})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '空闲房源获取失败'})


class SetRenterCollectView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            renter_id = data.get('renter_id')
            house_id = data.get('house_id')

            # 先查询是否已存在相同的收藏记录
            existing_collect = SysRenterCollect.objects.filter(
                renter_id=renter_id,
                house_id=house_id
            ).first()

            if existing_collect:
                # 如果已存在，可以返回提示信息或什么都不做
                return JsonResponse({'code': 400, 'info': '该房源已在收藏列表中'})

            # 如果不存在，则新建记录
            renter_collect_info = SysRenterCollect(renter_id=renter_id, house_id=house_id)
            renter_collect_info.save()
            return JsonResponse({'code': 200, 'info': '收藏成功'})

        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '收藏失败'})


class DelRenterCollectView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            renter_id = data.get('renter_id')
            house_id = data.get('house_id')
            print(house_id)
            print(renter_id)
            # 查找要删除的收藏记录
            collect_record = SysRenterCollect.objects.filter(
                renter_id=renter_id,
                house_id=house_id
            ).first()

            if not collect_record:
                # 记录不存在
                return JsonResponse({'code': 400, 'info': '收藏记录不存在'})

            # 删除记录
            collect_record.delete()
            return JsonResponse({'code': 200, 'info': '取消收藏成功'})

        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '取消收藏失败'})


class GetRenterCollectView(View):
    def post(self, request):
        try:
            # 获取参数
            data = json.loads(request.body.decode("utf-8"))
            renter_id = data.get('renter_id')
            # 通过renter_id查询收藏记录，collect_records中存放的对应收藏记录
            # 每一个收藏记录都是一个SysRenterCollect的模型对象，包含的house字段为SysHouseInformation模型对象
            # 即collect_records.house是SysHouseInformation模型对象
            collect_records = SysRenterCollect.objects.filter(
                renter_id=renter_id
            ).select_related('house')

            # 如果没有收藏记录
            if not collect_records.exists():
                return JsonResponse({'code': 200, 'data': [], 'info': '暂无收藏记录'})
            # 给收藏记录排序
            sorted_collect_records = sorted(collect_records, reverse=True)
            # 构建返回数据数组
            houses_data = []
            # record为SysRenterCollect模型对象，house是SysHouseInformation模型对象
            for record in sorted_collect_records:
                # house是SysHouseInformation模型对象
                house = record.house
                house_id = house.id
                landlord_id = SysLandlordHouse.objects.get(house_id=house_id).landlord_id
                landlord_obj = SysUser.objects.get(id=landlord_id)
                landlord_name = landlord_obj.username
                landlord_phone_number = landlord_obj.phone_number
                collected_time = record.collected_time
                # 根据 SysHouseInformation 模型字段获取 house 模型字段数据
                house_info = SysHouseInformationSerializer(house).data
                house_info.update({
                    'collected_time': collected_time,
                    'landlord_name': landlord_name,
                    'landlord_phone_number': landlord_phone_number
                })
                houses_data.append(house_info)

            return JsonResponse({
                'code': 200,
                'data': houses_data,
                'info': '获取成功',
            })

        except Exception as e:
            print(e)
            return JsonResponse({
                'code': 500,
                'errorInfo': '服务器错误，获取收藏列表失败',
            })


class SetReservationView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            renter_id = data.get('renter_id')
            house_id = data.get('house_id')
            selected_date = data.get('selectedDate')
            selected_time = data.get('selectedTime')
            house_status = SysHouseInformation.objects.get(id=house_id).status
            if house_status == '已出租':
                return JsonResponse({'code': 400, 'errorInfo': '该房屋已出租'})
            if house_status == '未通过':
                return JsonResponse({'code': 400, 'errorInfo': '该房屋目前已被冻结'})
            record = SysLandlordHouse.objects.filter(house_id=house_id).first()
            landlord_id = record.landlord_id
            reservation_record = SysReservation.objects.filter(
                renter_id=renter_id,
                house_id=house_id,
                landlord_id=landlord_id
            ).first()
            if not reservation_record:
                house_number = SysHouseInformation.objects.get(id=house_id).house_number
                obj_reservation = SysReservation(renter_id=renter_id, house_id=house_id, scheduled_date=selected_date,
                                                 landlord_id=landlord_id, scheduled_time=selected_time,
                                                 house_number=house_number)
                obj_reservation.save()
                return JsonResponse({'code': 200})
            return JsonResponse({'code': 400, 'errorInfo': '请勿重复预约'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，看房预约失败'})


class ConfirmReservationView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            reservation_id = data.get('reservation_id')
            obj_reservation = SysReservation.objects.get(id=reservation_id)
            obj_reservation.status = '预约已确认'
            obj_reservation.save()
            return JsonResponse({'code': 200, 'info': '处理成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，处理预约失败'})


class CancelReservationView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            reservation_id = data.get('reservation_id')
            obj_reservation = SysReservation.objects.get(id=reservation_id)
            obj_reservation.status = '预约已取消'
            obj_reservation.save()
            return JsonResponse({'code': 200, 'info': '处理成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，处理预约失败'})


class EndReservationView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            reservation_id = data.get('reservation_id')
            obj_reservation = SysReservation.objects.get(id=reservation_id)
            obj_reservation.status = '看房已结束'
            obj_reservation.save()
            return JsonResponse({'code': 200, 'info': '处理成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，处理预约失败'})


class DelReservationView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            reservation_id = data.get('reservation_id')
            obj_reservation = SysReservation.objects.get(id=reservation_id)
            obj_reservation.delete()
            return JsonResponse({'code': 200, 'info': '处理成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，处理预约失败'})


class RenterGetReservationView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            renter_id = data.get('renter_id')
            reservation_records = SysReservation.objects.filter(
                renter_id=renter_id,
            )
            sorted_reservation_records = sorted(reservation_records, reverse=True)
            houses_data = []
            # record是SysReservation的模型对象，record.house是SysHouseInformation的模型对象
            for record in sorted_reservation_records:
                house_data = SysReservationSerializer(record).data
                print(house_data)
                landlord_id = house_data['landlord']
                obj_landlord = SysUser.objects.get(id=landlord_id)
                # 将房东信息添加到house_data中
                house_data['landlord_name'] = obj_landlord.username
                house_data['landlord_phone_number'] = obj_landlord.phone_number
                houses_data.append(house_data)
            return JsonResponse({'code': 200, 'houses_data': houses_data})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，获取看房预约记录失败'})


class LandlordGetReservationView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            landlord_id = data.get('landlord_id')
            reservation_records = SysReservation.objects.filter(
                landlord_id=landlord_id,
            )
            sorted_reservation_records = sorted(reservation_records, reverse=True)
            houses_data = []
            # record是SysReservation的模型对象，record.house是SysHouseInformation的模型对象
            for record in sorted_reservation_records:
                house_data = SysReservationSerializer(record).data
                renter_id = house_data['renter']
                obj_renter = SysUser.objects.get(id=renter_id)
                # 将房东信息添加到house_data中
                house_data['renter_name'] = obj_renter.username
                house_data['renter_phone_number'] = obj_renter.phone_number
                houses_data.append(house_data)
            return JsonResponse({'code': 200, 'houses_data': houses_data})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，获取看房预约记录失败'})


class SetReportedHouseView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            house_id = data.get('house_id')
            reporter_id = data.get('reporter_id')
            house_number = data.get('house_number')
            report_content = data.get('report_content')
            obj_reported_house = SysReportedHouse.objects.filter(
                reporter_id=reporter_id, house_id=house_id
            ).first()
            if not obj_reported_house:
                object_report = SysReportedHouse(reporter_id=reporter_id, house_number=house_number,
                                                 report_content=report_content, house_id=house_id)

                object_report.save()
                return JsonResponse({'code': 200, 'info': '举报成功，等待管理员审核'})
            else:
                return JsonResponse({'code': 400, 'errorInfo': '举报审核中，请勿重复举报'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，举报失败'})


class GetReportedHouseView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            reporter_id = data.get('reporter_id')
            reported_houses = SysReportedHouse.objects.filter(
                reporter_id=reporter_id
            ).select_related('house')
            if reported_houses:
                sorted_reported_houses = sorted(reported_houses, reverse=True)
                report_datas = []
                for house in sorted_reported_houses:
                    report_datas.append(SysReportedHouseSerializer(house).data)
                return JsonResponse({'code': 200, 'data': report_datas, 'info': '获取成功'})
            else:
                return JsonResponse({'code': 400, 'errorInfo': '暂无举报记录'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，获取举报房屋列表失败'})


class DelReportedHouseView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            report_id = data.get('report_id')
            obj_report = SysReportedHouse.objects.get(id=report_id)
            obj_report.delete()
            return JsonResponse({'code': 200, 'info': '删除成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，处理举报失败'})


class GetLandlordNameView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            house_id = data.get('house_id')
            obj = SysLandlordHouse.objects.get(house_id=house_id)
            landlord_id = obj.landlord_id
            obj_landlord = SysUser.objects.get(id=landlord_id)
            landlord_name = obj_landlord.username
            landlord_phone_number = obj_landlord.phone_number
            return_data = {'landlord_name': landlord_name, 'landlord_phone_number': landlord_phone_number}
            return JsonResponse({'code': 200, 'data': return_data})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，获取房东信息失败'})


class SetOrderView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            obj_house = SysHouseInformation.objects.get(house_number=data['house'])
            obj_test = SysOrder.objects.filter(house=data['house'], renter=data['renter'], status='租赁中').first()
            if obj_test:
                return JsonResponse({'code': 400, 'errorInfo': '该房屋已被您租赁'})
            if obj_house.status == '已出租':
                return JsonResponse({'code': 400, 'errorInfo': '此房屋已出租'})
            if obj_house.status == '已下架':
                return JsonResponse({'code': 400, 'errorInfo': '此房屋已被房东下架暂不出租'})
            if obj_house.status == '未通过':
                return JsonResponse({'code': 400, 'errorInfo': '该房屋目前已被管理员冻结'})
            # 计算截止日期：基于创建时间往后推一年
            create_time = datetime.now()
            rental_duration = create_time + timedelta(days=365)
            # 设置截止日期为一年后的日期字符串
            data['rental_duration'] = rental_duration

            # 序列化包含截止日期的数据
            obj_order = SysOrderSerializer(data=data)
            if obj_order.is_valid():
                obj_order.save()
                obj_house.status = '已出租'
                obj_house.renter = data['renter']
                obj_house.save()
                return JsonResponse({'code': 200, 'info': '创建订单成功'})
            else:
                return JsonResponse({'code': 400, 'errorInfo': '创建订单失败'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，创建订单失败'})


class GetOrderView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            orders = SysOrder.objects.filter(renter=data)
            if not orders:
                orders = SysOrder.objects.filter(landlord=data)
            sorted_orders = sorted(orders, reverse=True)
            serialize_data = []
            current_time = datetime.now()
            for order in sorted_orders:
                # 计算已过去的天数和应付金额
                if order.create_time and order.status == '租赁中':
                    # 计算从创建时间到当前时间的天数差
                    days_passed = (current_time - order.create_time).days
                    # 每30天为一个计费周期
                    billing_cycles = days_passed // 30
                    # 如果不足30天但已过去时间，至少计1个周期
                    if days_passed >= 0 and billing_cycles == 0:
                        billing_cycles = 1
                    # 计算应付金额：月租 * 计费周期数，计算待付款金额：应付金额 - 已付金额
                    due_amount = order.price * billing_cycles
                    pending_amount = due_amount - order.paid_amount
                    # 同步更新数据库中的待付金额和已付金额
                    order.due_amount = due_amount
                    order.pending_amount = pending_amount
                    if current_time > order.rental_duration:
                        order.status = '已到期'
                    order.save(update_fields=['due_amount', 'pending_amount'])
                order_data = SysOrderSerializer(order).data
                order_data['order_visible'] = False
                serialize_data.append(order_data)
            return JsonResponse({'code': 200, 'data': serialize_data})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，获取订单失败'})


class DeleteOrderView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            obj_order = SysOrder.objects.get(id=data)
            obj_order.delete()
            return JsonResponse({'code': 200, 'info': '删除成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，处理预约失败'})
