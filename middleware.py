from datetime import datetime

from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from jwt import ExpiredSignatureError, PyJWTError, InvalidTokenError
from rest_framework_jwt.settings import api_settings


class JwtAuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        white_list = {"/user/Login", "/user/Register"}  # 请求白名单
        path = request.path
        if path not in white_list and not path.startswith("/media"):
            print("要进行 token 验证")
            token = request.META.get('HTTP_AUTHORIZATION')
            print('token:', token)
            try:
                # 解码并验证 token
                jwt_decode_handler = api_settings.JWT_DECODE_HANDLER
                payload = jwt_decode_handler(token)

                # 检查 token 是否需要刷新 (剩余有效期小于 5分钟)
                exp_timestamp = payload.get('exp', 0)
                current_timestamp = datetime.now().timestamp()
                time_remaining = exp_timestamp - current_timestamp

                # 如果剩余时间小于 300 秒 (5 分钟),则生成新 token
                if time_remaining < 300:
                    # 重新生成 token
                    jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
                    jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER
                    user_id = payload.get('user_id')
                    from user.models import SysUser
                    user = SysUser.objects.get(id=user_id)
                    new_payload = jwt_payload_handler(user)
                    new_token = jwt_encode_handler(new_payload)
                    request.new_token = new_token

            except ExpiredSignatureError:
                return JsonResponse({'code': 408, 'errorInfo': 'Token 过期，请重新登录'})
            except InvalidTokenError:
                return JsonResponse({'code': 409, 'errorInfo': 'Token 验证失败'})
            except PyJWTError:
                return JsonResponse({'code': 410, 'errorInfo': 'Token 验证异常!'})
            except Exception as e:
                print(f'Token 刷新异常：{e}')

        else:
            print("不需要 token 验证")
            return None

    def process_response(self, request, response):
        # 在响应中添加新的 token
        # 如果请求中生成了新 token，则添加到响应头中
        if hasattr(request, 'new_token'):
            response['Authorization'] = request.new_token
            print('新 Token 已添加到响应头')
        return response
