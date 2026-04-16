import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2

class PerceptionNode(Node):
    def __init__(self):
        super().__init__('perception_node')
        
        # الاشتراك في الكاميرا
        self.subscription = self.create_subscription(
            Image, '/camera_frames', self.listener_callback, 10)
            
        # الناشر لحالة الوجه (لنود السلوك)
        self.face_pub = self.create_publisher(String, '/face_data', 10)
        
        self.bridge = CvBridge()
        
        # تحميل ملف التعرف على الوجه (OpenCV Pre-trained)
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        self.get_logger().info('Perception Node (Student 1) - Face Detection Started')

    def listener_callback(self, data):
        # 1. تحويل صورة الـ ROS لصورة OpenCV
        frame = self.bridge.imgmsg_to_cv2(data, 'bgr8')
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 2. الكشف عن الوجوه
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        face_status = "No Face"
        
        if len(faces) > 0:
            face_status = "Face Detected"
            # رسم مربع حول الوجه للتأكد
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                
                # منطق بسيط للـ Looking Away (لو الوجه بعيد عن المركز)
                center_x = x + (w/2)
                if center_x < 150 or center_x > 490:
                    face_status = "Looking Away"
        
        # 3. نشر النتيجة
        msg = String()
        msg.data = face_status
        self.face_pub.publish(msg)
        
        # عرض الكاميرا للتجربة
        cv2.putText(frame, f"Face: {face_status}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Student 1 - Face Detection", frame)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = PerceptionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()
