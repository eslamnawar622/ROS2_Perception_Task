import rclpy
from rclpy.node import Node
from std_msgs.msg import String
# استيراد نوع الخدمة (سنستخدم String مؤقتاً لتبسيط المهمة)
from example_interfaces.srv import Trigger 

class RuleEvaluationNode(Node):
    def __init__(self):
        super().__init__('rule_node')
        
        # 1. الاشتراك في حالة السلوك (من نود 2)
        self.subscription = self.create_subscription(
            String, '/behavior_state', self.behavior_callback, 10)
        
        # 2. الناشر لحدث المخالفة (إلى نود 5)
        self.violation_publisher = self.create_publisher(
            String, '/violation_event', 10)
        
        # 3. تقديم خدمة الاستعلام عن المخالفة
        self.srv = self.create_service(Trigger, '/check_violation', self.check_violation_callback)
        
        self.current_behavior = "Normal"
        self.get_logger().info('Rule Evaluation Node (Student 4) Started')

    def behavior_callback(self, msg):
        self.current_behavior = msg.data
        
        # تطبيق القواعد (Rule Evaluation)
        # لو السلوك فيه موبايل أو غياب وجه أو قرب زيادة عن اللزوم
        violations = ["Using Prohibited Object", "Looking Away / Absence", "Unusual Distance"]
        
        if any(v in self.current_behavior for v in violations):
            violation_msg = String()
            violation_msg.data = f"RULE BROKEN: {self.current_behavior}"
            self.violation_publisher.publish(violation_msg)
            self.get_logger().warn(f'Violation Detected: {violation_msg.data}')

    def check_violation_callback(self, request, response):
        # منطق الخدمة: بترد لو فيه مخالفة حالية ولا لا
        if self.current_behavior != "Normal":
            response.success = True
            response.message = f"Status: Violation ({self.current_behavior})"
        else:
            response.success = False
            response.message = "Status: Clear"
        return response

def main(args=None):
    rclpy.init(args=args)
    node = RuleEvaluationNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
