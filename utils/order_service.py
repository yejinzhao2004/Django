"""
订单处理工具类
用于处理订单相关的业务逻辑，避免代码重复
"""
from datetime import datetime

from house.models import SysOrderSerializer


class OrderService:
    """订单服务类，提供订单相关的通用处理方法"""

    @staticmethod
    def process_order_data(order):
        """
        处理单个订单的数据，包括计算应付金额、待付款金额等
        
        Args:
            order: SysOrder模型实例
            
        Returns:
            dict: 包含序列化后的订单数据和额外字段
        """
        current_time = datetime.now()

        # 计算已过去的天数和应付金额
        if order.create_time and order.status == '租赁中':
            if current_time > order.rental_duration:
                # 将最大时间设置为租约到期时间
                current_time = order.rental_duration
                order.result = "租户应当缴清待缴清的款项，当双方均无异议时，房东有权将租户的押金退回给租户。"
                order.status = '待完结'
                order.save(update_fields=['status', 'result'])
            # 计算从创建时间到当前时间的天数差
            days_passed = (current_time - order.create_time).days
            # 每30天为一个计费周期
            billing_cycles = (days_passed // 30) + 1
            # 计算应付金额：月租 * 计费周期数，计算待付款金额：应付金额 - 已付金额
            due_amount = order.price * billing_cycles
            pending_amount = due_amount - order.paid_amount
            if pending_amount < 0:
                pending_amount = 0
            # 同步更新数据库中的待付金额和已付金额
            order.due_amount = due_amount
            order.pending_amount = pending_amount
            order.save(update_fields=['due_amount', 'pending_amount'])

        # 序列化订单数据
        order_data = SysOrderSerializer(order).data
        order_data['order_visible'] = False

        return order_data

    @staticmethod
    def process_orders_list(orders):
        """
        处理订单列表，对每个订单应用process_order_data方法
        
        Args:
            orders: SysOrder查询集或列表
            
        Returns:
            list: 处理后的订单数据列表
        """

        serialize_data = []
        sorted_orders = sorted(orders, reverse=True)

        for order in sorted_orders:
            order_data = OrderService.process_order_data(order)
            serialize_data.append(order_data)

        return serialize_data
