import json
import os
from datetime import datetime, timedelta

from django.http import JsonResponse
from django.views import View
from rest_framework_jwt.settings import api_settings

from DjangoProject1 import settings
from house.models import SysHouseInformation, SysHouseInformationSerializer, SysOrder
from menu.models import SysMenu, SysMenuSerializer
from role.models import SysRole, SysRoleSerializer, SysUserRole
from user.models import SysUser, SysUserSerializer


class LoginView(View):
    def post(self, request):
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        try:
            # 根据返回的用户名和密码在数据库获取用户信息
            user = SysUser.objects.get(username=username, password=password)
            # 创建token身份令牌
            jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
            jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER
            payload = jwt_payload_handler(user)
            token = jwt_encode_handler(payload)

            # 使用ORM替代原生SQL - 获取用户角色
            # 通过关联表中用户id来从关系表中提取对应的身份id，也就是身份信息表的外键，然后通过filter筛选该外键对应的身份
            role = SysRole.objects.filter(
                sysuserrole__user_id=user.id
            ).first()

            serializer_role = SysRoleSerializer(role).data

            # 使用ORM替代原生SQL - 获取角色对应的菜单
            # 通过关联表中身份id来从关系表中提取对应的菜单id，也就是菜单信息表的外键，然后通过filter筛选该外键对应的菜单
            serializer_menu_list = []
            menu_list = SysMenu.objects.filter(
                sysrolemenu__role_id=role.id
            ).distinct()
            sorted_menu_list = sorted(menu_list)
            for sysMenu in sorted_menu_list:
                serializer_menu_list.append(SysMenuSerializer(sysMenu).data)

            user.login_date = datetime.now()
            user.save(update_fields=['login_date'])
        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '用户名或者密码错误'})
        return JsonResponse({
            'code': 200,
            'info': "登录成功",
            'user': SysUserSerializer(user).data,
            'token': token,
            'menuList': serializer_menu_list,
            'role': serializer_role,
        })


class SaveView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            print(data)
            user_id = data.get('id')

            user = SysUser.objects.get(id=user_id)
            serializer = SysUserSerializer(user, data=data, partial=True)

            if serializer.is_valid():
                obj_serializer = serializer.save()
                obj_data = SysUserSerializer(obj_serializer).data
                return JsonResponse({'code': 200, 'data': obj_data})
            else:
                return JsonResponse({'code': 400, 'errorInfo': serializer.errors})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '更新失败'})


class PwdView(View):
    def post(self, request):
        data = json.loads(request.body)
        user_id = data['id']
        old_password = data['oldPassword']
        new_password = data['newPassword']
        confirm_password = data['confirmPassword']
        obj_user = SysUser.objects.get(id=user_id)
        if obj_user.password == old_password:
            if new_password == confirm_password:
                if new_password != old_password:
                    obj_user.password = new_password
                    obj_user.save()
                    return JsonResponse({'code': 200})
                else:
                    return JsonResponse({'code': 411, 'errorInfo': '新密码不能和旧密码一致.'})
            else:
                return JsonResponse({'code': 412, 'errorInfo': '两次输入的密码不一致.'})
        else:
            return JsonResponse({'code': 413, 'errorInfo': '旧密码错误.'})


class ImageView(View):
    def post(self, request):
        file = request.FILES.get('avatar')
        if file:
            file_name = file.name
            suffix_name = file_name[file_name.rfind("."):]
            new_file_name = datetime.now().strftime('%Y%m%d%H%M%S') + suffix_name
            file_path = str(settings.MEDIA_ROOT) + "/userAvatar/" + new_file_name
            try:
                # with 的好处：文件操作结束后会自动关闭，避免资源泄漏。
                with open(file_path, 'wb') as f:
                    # .chunks() 是 Django 提供的方法，用于分块读取上传的文件内容。
                    for chunk in file.chunks():
                        f.write(chunk)
                return JsonResponse({'code': 200, 'title': new_file_name})
            except Exception as e:
                print(e)
                return JsonResponse({'code': 500, 'errorInfo': '上传头像失败.'})
        else:
            return JsonResponse({'code': 400, 'errorInfo': '请选择上传文件'})


class AvatarView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            user_id = data['id']
            avatar = data['avatar']
            obj_user = SysUser.objects.get(id=user_id)
            if obj_user.avatar != avatar:
                obj_user.avatar = avatar
                obj_user.save()
                return JsonResponse({'code': 200})
            else:
                return JsonResponse({'code': 400, 'errorInfo': '请勿重复上传相同的文件'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '执行失败'})


class DeleteImageView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            filename = data.get('filename')
            file_path = os.path.join(settings.MEDIA_ROOT, 'userAvatar', filename)
            if os.path.exists(file_path):
                os.remove(file_path)
                return JsonResponse({'code': 200})
            else:
                return JsonResponse({'code': 400, 'errorInfo': '首次上传头像'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器出错了'})


class RegisterView(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            username = data.get('username')
            password = data.get('password')
            email = data.get('email')
            role = data.get('role')
            phone_number = data.get('phone_number')
            if SysUser.objects.filter(username=username).exists():
                return JsonResponse({
                    'code': 400,
                    'errorInfo': '用户名已存在',
                    'data': None
                })
            if SysUser.objects.filter(phone_number=phone_number).exists():
                return JsonResponse({
                    'code': 400,
                    'errorInfo': '手机号已存在',
                    'data': None
                })
            if SysUser.objects.filter(email=email).exists():
                return JsonResponse({
                    'code': 400,
                    'errorInfo': '邮箱已存在',
                    'data': None
                })
            role_value = None
            if role == 'houser':
                role_value = 2
            if role == 'renter':
                role_value = 3
            create_time = datetime.now()
            user = SysUser(username=username, password=password, email=email, phone_number=phone_number,
                           create_time=create_time, status="启用")
            user.save()
            user_role = SysUserRole(user_id=user.id, role_id=role_value)
            user_role.save()
            return JsonResponse({
                'code': 200,
                'info': '注册成功',
            })
        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '注册失败'})


class GetUserInfo(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            user = SysUser.objects.get(username=data.get('user_name'))
            user_data = SysUserSerializer(user).data

            return JsonResponse({
                'code': 200,
                'data': {
                    'phone_number': user_data.get('phone_number')
                }
            })
        except Exception as e:
            print(e)
            return JsonResponse({'code': 404, 'errorInfo': '获取信息失败'})


class GetHouseList(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            user_id = data.get('user_id')
            # 使用ORM替代原生SQL - 获取房东房源
            # 通过关联表中房东id来从关系表中提取对应的房屋id，也就是房屋信息表的外键，然后通过filter筛选该外键对应的房屋
            house_list = SysHouseInformation.objects.filter(
                syslandlordhouse__landlord_id=user_id
            ).distinct()

            sorted_house_list = sorted(house_list, reverse=True)

            serializer_house_list = []
            for sysHouse in sorted_house_list:
                serializer_house_list.append(SysHouseInformationSerializer(sysHouse).data)
            return JsonResponse({'code': 200, 'houseList': serializer_house_list})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误'})


class GetBalance(View):
    def post(self, request):
        try:
            user_id = json.loads(request.body.decode("utf-8"))
            user = SysUser.objects.get(id=user_id)
            return JsonResponse({'code': 200, 'balance': user.balance})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误'})


class PayDeposit(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            tenant_id = data.get('user_id')
            deposit = data.get('deposit')
            tenant = SysUser.objects.get(id=tenant_id)
            if deposit > tenant.balance:
                return JsonResponse({'code': 400, 'errorInfo': '余额不足'})
            else:
                tenant.balance -= deposit
                tenant.save()
                return JsonResponse({'code': 200, 'balance': tenant.balance})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误'})


class MoveOut(View):
    def post(self, request):
        try:
            order_id = json.loads(request.body.decode("utf-8"))
            order_obj = SysOrder.objects.get(id=order_id)
            order_obj.status = '待退租'
            order_obj.result = '租客应缴清未缴清的款项，待房东确认后，扣除押金中的一个月月租作为赔偿金，退回其余押金即可退租成功'
            order_obj.save(update_fields=['status', 'result'])
            return JsonResponse({'code': 200, 'info': '等待房东确认退租请求'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误'})


class Payment(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            order_id = data.get('order_id')
            money = data.get('amount')
            order_obj = SysOrder.objects.get(id=order_id)
            renter_obj = SysUser.objects.get(username=order_obj.renter)
            landlord_obj = SysUser.objects.get(username=order_obj.landlord)
            if money > renter_obj.balance:
                return JsonResponse({'code': 400, 'errorInfo': '余额不足'})
            order_obj.paid_amount += money
            order_obj.pending_amount -= money
            order_obj.save(update_fields=['paid_amount', 'pending_amount'])
            landlord_obj.balance += money
            renter_obj.balance -= money
            landlord_obj.save(update_fields=['balance'])
            renter_obj.save(update_fields=['balance'])
            return JsonResponse({'code': 200, 'info': '支付成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误'})


class LeaseRenewal(View):
    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            obj_order = SysOrder.objects.get(id=data)
            obj_order.rental_duration = obj_order.rental_duration + timedelta(days=365)
            obj_order.save()
            return JsonResponse({'code': 200, 'info': '续租成功', 'rental_duration': obj_order.rental_duration})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，处理续租失败'})


class ConfirmEndTheOrder(View):
    def post(self, request):
        try:
            order_id = json.loads(request.body.decode("utf-8"))
            order_obj = SysOrder.objects.get(id=order_id)
            renter_username = order_obj.renter
            landlord_username = order_obj.landlord
            house_number = order_obj.house
            price = order_obj.price
            deposit = order_obj.deposit
            if order_obj.status == '待退租':
                landlord = SysUser.objects.get(username=landlord_username)
                landlord.balance += price
                landlord.save(update_fields=['balance'])
                renter = SysUser.objects.get(username=renter_username)
                renter.balance += deposit - price
                renter.save(update_fields=['balance'])
                order_obj.status = '已退租'
                order_obj.result = '租客提前退租，于押金中扣除租客一个月月租作为赔偿金进入房东的账户，其余押金退回给租客。'
                order_obj.save(update_fields=['status', 'result'])
            if order_obj.status == '待结单':
                renter = SysUser.objects.get(username=renter_username)
                renter.balance += deposit
                renter.save(update_fields=['balance'])
                order_obj.status = '已结单'
                order_obj.result = '租期届满，租赁双方无异议，租赁关系解除，押金已全额退回租客'
                order_obj.save(update_fields=['status', 'result'])
            house = SysHouseInformation.objects.get(house_number=house_number)
            house.status = '空闲中'
            house.renter = None
            house.save(update_fields=['status', 'renter'])
            return JsonResponse({'code': 200, 'info': '确认结束订单并退还押金成功'})
        except Exception as e:
            print(e)
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误，处理退租失败'})
