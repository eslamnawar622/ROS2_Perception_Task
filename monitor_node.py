import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2

class SystemMonitorNode(Node):
    def __init__(self):
        super().__init__('monitor_node')
        self.bridge = CvBridge()
        
        # الاشتراك في كل التوبيكات المهمة
        self.image_sub = self.create_subscription(Image, '/camera_frames', self.image_callback, 10)
        self.behavior_sub = self.create_subscription(String, '/behavior_state', self.behavior_callback, 10)
        self.violation_sub = self.create_subscription(String, '/violation_event', self.violation_callback, 10)
        
        # متغيرات لتخزين آخر حالة وصلتنا
        self.current_behavior = "Analyzing..."
        self.last_violation = "No Violations"
        self.violation_alert = False # لتغيير لون الإطار
        
        self.get_logger().info('System Monitor Node (Student 4/6) Started')

    def behavior_callback(self, msg):
        self.current_behavior = msg.data

    def violation_callback(self, msg):
        self.last_violation = msg.data
        self.violation_alert = True # تشغيل الإنذار البصري

    def image_callback(self, data):
        frame = self.bridge.imgmsg_to_cv2(data, 'bgr8')
        
        # إعداد لوحة التحكم (Dashboard)
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (640, 100), (0, 0, 0), -1) # شريط أسود في الأعلى
        
        # تحديد لون النص بناءً على وجود مخالفة
        text_color = (0, 0, 255) if self.violation_alert else (0, 255, 0)
        
        # كتابة البيانات على الشاشة
        cv2.putText(frame, f"Behavior: {self.current_behavior}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Status: {self.last_violation}", (10, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, text_color, 2)
        
        # رسم إطار أحمر لو فيه مخالفة
        if self.violation_alert:
            cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), (0, 0, 255), 10)
            # إعادة ضبط التنبيه بعد 20 فريم مثلاً عشان ميثبتش للأبد
            self.violation_alert = False if self.current_behavior == "Normal" else True

        cv2.imshow("Exam Proctoring - System Monitor", frame)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = SystemMonitorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()
