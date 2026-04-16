#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from std_msgs.msg import String
import time
# استخدمنا Fibonacci لأنه متاح دائماً في example_interfaces لتجنب ImportError
from example_interfaces.action import Fibonacci 

class AlertActionNode(Node):
    def __init__(self):
        super().__init__('alert_node')
        
        # 1. الاشتراك في أحداث المخالفات
        self.subscription = self.create_subscription(
            String, '/violation_event', self.violation_callback, 10)
            
        # 2. إنشاء خادم الأكشن (Action Server)
        self._action_server = ActionServer(
            self,
            Fibonacci,
            'trigger_alert',
            self.execute_callback)
            
        self.get_logger().info('Alert Action Node (Student 5) Started and Ready')

    def violation_callback(self, msg):
        # طباعة تحذير فوري في التيرمينال
        self.get_logger().error(f'!!! VIOLATION DETECTED !!! : {msg.data}')

    async def execute_callback(self, goal_handle):
        self.get_logger().info('Executing Alert Action Sequence...')
        
        feedback_msg = Fibonacci.Feedback()
        
        # محاكاة عملية الإنذار لمدة 3 ثواني
        for i in range(1, 4):
            self.get_logger().info(f'Alerting... Second {i}')
            # في Fibonacci، الـ feedback يحتاج حقل sequence
            feedback_msg.sequence = [i]
            goal_handle.publish_feedback(feedback_msg)
            time.sleep(1)
            
        goal_handle.succeed()
        result = Fibonacci.Result()
        # نرسل نتيجة الأكشن
        return result

def main(args=None):
    rclpy.init(args=args)
    node = AlertActionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
