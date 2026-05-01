from django.db import models
from rest_framework import serializers

from user.models import SysUser


# Create your models here.
class SysHouseInformation(models.Model):
    id = models.AutoField(primary_key=True)
    house_number = models.CharField(max_length=100, unique=True, verbose_name="产权编号")
    house_type = models.CharField(max_length=100, verbose_name="房屋类型")
    house_layout = models.CharField(max_length=100, verbose_name="户型结构")
    area = models.CharField(max_length=100, verbose_name="房屋面积")
    floor_level = models.CharField(max_length=100, verbose_name="房屋楼层")
    face = models.CharField(max_length=100, verbose_name="房屋朝向")
    position = models.CharField(max_length=100, verbose_name="房屋地址")
    price = models.IntegerField(verbose_name="房屋月租")
    create_time = models.DateTimeField(null=True, blank=True, auto_now_add=True, verbose_name="创建时间")
    renter = models.CharField(null=True, blank=True, max_length=50, verbose_name="租客名称", )
    status = models.CharField(null=True, blank=True, max_length=50, verbose_name="房源状态", )
    reject_reason = models.CharField(null=True, blank=True, max_length=50, verbose_name="拒绝理由", )

    # __lt__对应的是运算符'<'小于号,
    def __lt__(self, other):
        return self.id < other.id

    class Meta:
        db_table = "sys_house_information"


class SysHouseInformationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysHouseInformation
        fields = "__all__"


class SysLandlordHouse(models.Model):
    id = models.AutoField(primary_key=True)
    landlord = models.ForeignKey(SysUser, on_delete=models.PROTECT)
    house = models.ForeignKey(SysHouseInformation, on_delete=models.PROTECT)

    class Meta:
        db_table = "sys_landlord_house"


class SysOrder(models.Model):
    id = models.AutoField(primary_key=True)
    renter = models.CharField(max_length=50, verbose_name="租客姓名")
    landlord = models.CharField(max_length=50, verbose_name="房东姓名")
    landlord_phone = models.CharField(max_length=50, verbose_name="房东号码")
    renter_phone = models.CharField(max_length=50, verbose_name="租客号码")
    house = models.CharField(max_length=50, verbose_name="房屋id")
    status = models.CharField(default="租赁中", max_length=20, verbose_name="订单状态", )
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    rental_duration = models.DateTimeField(null=True, blank=True, verbose_name="截止日期")
    paid_amount = models.IntegerField(default=0, verbose_name="已付金额")
    due_amount = models.IntegerField(default=0, verbose_name="应付金额")
    pending_amount = models.IntegerField(default=0, verbose_name="待付金额")
    deposit = models.IntegerField(verbose_name="押金")
    price = models.IntegerField(verbose_name="房屋月租")
    payment_method = models.CharField(max_length=50, verbose_name="押金规则")
    position = models.CharField(max_length=50, verbose_name="房屋地址")
    regulations = models.CharField(max_length=50, verbose_name="合同条例")
    result = models.CharField(max_length=50, null=True, blank=True, verbose_name="结果")

    class Meta:
        db_table = "sys_order"

    def __lt__(self, other):
        return self.id < other.id


class SysOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysOrder
        fields = "__all__"


class SysRenterCollect(models.Model):
    id = models.AutoField(primary_key=True)
    renter = models.ForeignKey(SysUser, on_delete=models.PROTECT)
    house = models.ForeignKey(SysHouseInformation, on_delete=models.PROTECT)
    collected_time = models.DateTimeField(auto_now_add=True, verbose_name="收藏时间")

    # __lt__对应的是运算符'<'小于号,
    def __lt__(self, other):
        return self.id < other.id

    class Meta:
        db_table = "sys_renter_collect"


class SysReservation(models.Model):
    id = models.AutoField(primary_key=True)
    landlord = models.ForeignKey(SysUser, on_delete=models.PROTECT, related_name='landlord_reservations')
    house = models.ForeignKey(SysHouseInformation, on_delete=models.PROTECT, related_name='reservations')
    house_number = models.CharField(max_length=30, null=True, blank=True, verbose_name="房屋编号")
    renter = models.ForeignKey(SysUser, on_delete=models.PROTECT, related_name='renter_reservations')
    status = models.CharField(default="预约待确认", max_length=20, verbose_name="预约状态", )
    scheduled_date = models.CharField(max_length=50, verbose_name="预约日期")
    scheduled_time = models.CharField(max_length=50, verbose_name="预约时间")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    update_time = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    # __lt__对应的是运算符'<'小于号,
    def __lt__(self, other):
        return self.id < other.id

    class Meta:
        db_table = "sys_reservation"


class SysReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysReservation
        fields = "__all__"


class SysReportedHouse(models.Model):
    id = models.AutoField(primary_key=True)
    house = models.ForeignKey(SysHouseInformation, on_delete=models.PROTECT)
    house_number = models.CharField(max_length=100, null=True, blank=True, verbose_name="产权编号")
    reporter = models.ForeignKey(SysUser, on_delete=models.PROTECT, verbose_name="举报人id")
    report_content = models.CharField(max_length=500, verbose_name="举报内容")
    status = models.CharField(default="待处理", max_length=20, verbose_name="举报状态", )
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    result = models.CharField(max_length=500, null=True, blank=True, verbose_name="处理结果")

    # __lt__对应的是运算符'<'小于号,
    def __lt__(self, other):
        return self.id < other.id

    class Meta:
        db_table = "sys_reported_house"


class SysReportedHouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysReportedHouse
        fields = "__all__"
