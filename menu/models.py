from django.db import models
from rest_framework import serializers

from role.models import SysRole


# Create your models here.
class SysMenu(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, unique=True, verbose_name="菜单名称")
    icon = models.CharField(max_length=100, null=True, blank=True, verbose_name="菜单图标")
    path = models.CharField(max_length=200, null=True, blank=True, verbose_name="路由地址")
    remark = models.CharField(max_length=500, null=True, blank=True, verbose_name="备注")

    # __gt__对应的是运算符'>'大于号,
    def __lt__(self, other):
        return self.id < other.id  # 从小到大排序

    class Meta:
        db_table = "sys_menu"


class SysMenuSerializer(serializers.ModelSerializer):
    # 根据SysMenu的数据表字段结构进行序列化
    class Meta:
        model = SysMenu
        fields = '__all__'


class SysRoleMenu(models.Model):
    id = models.AutoField(primary_key=True)
    role = models.ForeignKey(SysRole, on_delete=models.PROTECT)
    menu = models.ForeignKey(SysMenu, on_delete=models.PROTECT)

    class Meta:
        db_table = "sys_role_menu"
