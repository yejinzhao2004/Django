from django.db import models
from rest_framework import serializers


# Create your models here.
class SysUser(models.Model):
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=100, unique=True, verbose_name="用户名")
    password = models.CharField(max_length=100, verbose_name="密码")
    avatar = models.CharField(max_length=255, null=True, blank=True, verbose_name="用户头像")
    email = models.CharField(max_length=100, null=True, blank=True, verbose_name="用户邮箱")
    phone_number = models.CharField(max_length=11, null=True, blank=True, verbose_name="手机号码")
    login_date = models.DateTimeField(null=True, blank=True, verbose_name="最后登录时间")
    status = models.CharField(default='启用', max_length=5, verbose_name="帐号状态(停用/启用) ")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    update_time = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    balance = models.IntegerField(default=0, verbose_name="用户余额")
    remark = models.CharField(max_length=500, null=True, blank=True, verbose_name="备注")

    def __lt__(self, other):
        return self.id < other.id

    class Meta:
        db_table = "sys_user"


# serializer序列器就是在当serializer（data=info）时候加载info这个模型数据
# 然后在serializer（info）.data时将info模型中的字段数据根据序列化器对应的数据表模型字段进行数据提取
# 自定义的SysUserSerializer类继承来自DRF的serializers的ModelSerializer类
class SysUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysUser
        fields = "__all__"
        read_only_fields = ('id', 'create_time', 'update_time')  # 只读字段
