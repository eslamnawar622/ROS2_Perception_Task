import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class BehaviorAnalysisNode(Node):
    def __init__(self):
        super().__init__('behavior_node')
        # 1. الاشتراك في التوبيكات الـ 3 الأساسية (مدخلات من نود 1 و 3)
        self.create_subscription(String, '/face_data', self.face_cb, 10)
        self.create_subscription(String, '/object_data', self.obj_cb, 10)
        self.create_subscription(String, '/depth_data', self.depth_cb, 10)
        
        # 2. الناشر للحالة النهائية (مخرجات لنود 4)
        self.pub = self.create_publisher(String, '/behavior_state', 10)
        
        # قيم ابتدائية عشان البرنامج ميهنجش لو الداتا اتأخرت
        self.face = "No Face"
        self.obj = "None"
        self.depth = "Safe Distance"
        
        # 3. التايمر: تنفيذ الـ Logic كل ثانية (1.0)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.get_logger().info('Behavior Analysis Node (Student 2) is Running...')

    def face_cb(self, msg): 
        self.face = msg.data
        
    def obj_cb(self, msg): 
        self.obj = msg.data
        
    def depth_cb(self, msg): 
        self.depth = msg.data
    
    def timer_callback(self):
        # منطق تحديد السلوك (Behavior Logic)
        state = "Normal"
        
        # ترتيب الأولويات مهم: الأجسام المحظورة أولاً
        if self.obj != "None": 
            state = f"Violation: Prohibited Object ({self.obj})"
        elif self.face == "No Face" or "Looking Away" in self.face: 
            state = "Warning: Looking Away / Absence"
        elif self.depth == "Too Close": 
            state = "Warning: Unusual Proximity"
        
        # إرسال الحالة النهائية
        msg = String()
        msg.data = state
        self.pub.publish(msg)
        # طباعة الحالة في التيرمينال للمتابعة
        self.get_logger().info(f'Published State: {state}')

def main(args=None):
    rclpy.init(args=args)
    node = BehaviorAnalysisNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
