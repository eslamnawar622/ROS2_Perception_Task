import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import torch
import numpy as np

class DepthNode(Node):
    def __init__(self):
        super().__init__('depth_node')
        # الاشتراك في الكاميرا 
        self.subscription = self.create_subscription(Image, '/camera_frames', self.listener_callback, 1)
        
        # الناشر المطلوب في التكليف 
        self.depth_publisher = self.create_publisher(String, '/depth_data', 10)
        
        self.bridge = CvBridge()
        
        # تحميل الموديل ونقله للـ GPU (RTX 3050) للسرعة
        self.get_logger().info('Loading MiDaS Model on GPU...')
        self.device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
        self.midas = torch.hub.load("intel-isl/MiDaS", "MiDaS_small").to(self.device)
        self.midas.eval()
        
        self.transform = torch.hub.load("intel-isl/MiDaS", "transforms").small_transform
        
        # تعريف الـ Parameter الخاص بالعتبة (Threshold)
        # رفعنا العتبة شوية لـ 0.7 عشان ندي مساحة حركة للطالب
        self.declare_parameter('depth_threshold', 0.7) 
        self.get_logger().info('Depth Estimation Node (Student 3) Started')

    def listener_callback(self, data):
        frame = self.bridge.imgmsg_to_cv2(data, 'bgr8')
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # معالجة الصورة لاستخراج العمق
        input_batch = self.transform(img_rgb).to(self.device)
        with torch.no_grad():
            prediction = self.midas(input_batch)
            prediction = torch.nn.functional.interpolate(
                prediction.unsqueeze(1),
                size=frame.shape[:2],
                mode="bicubic",
                align_corners=False,
            ).squeeze()

        depth_map = prediction.cpu().numpy()

        # --- التعديل الجوهري هنا ---
        # تحويل القيم لتكون بين 0 و 1 عشان الـ Threshold يشتغل صح
        depth_min = depth_map.min()
        depth_max = depth_map.max()
        normalized_depth = (depth_map - depth_min) / (depth_max - depth_min)
        
        # حساب متوسط العمق في منطقة "الوجه" (مركز الصورة)
        # المنطقة 200:400 هي قلب الشاشة
        avg_depth = np.mean(normalized_depth[200:400, 200:400]) 
        
        # قراءة العتبة من الـ Parameters 
        threshold = self.get_parameter('depth_threshold').value
        
        # تحديد الحالة وإرسالها
        # في MiDaS القيم الأكبر تعني أقرب للكاميرا
        depth_status = "Too Close" if avg_depth > threshold else "Safe Distance"
        
        msg = String()
        msg.data = depth_status
        self.depth_publisher.publish(msg)
        
        # العرض للتأكد (Visual Debugging)
        depth_norm_view = cv2.normalize(depth_map, None, 0, 255, norm_type=cv2.NORM_MINMAX, dtype=cv2.CV_8U)
        depth_color = cv2.applyColorMap(depth_norm_view, cv2.COLORMAP_MAGMA)
        
        # رسم مستطيل يوضح المنطقة اللي بنقيس فيها (البؤرة)
        cv2.rectangle(depth_color, (200, 200), (400, 400), (255, 255, 255), 2)
        cv2.putText(depth_color, f"Depth: {avg_depth:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(depth_color, f"Status: {depth_status}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0) if depth_status == "Safe Distance" else (0, 0, 255), 2)
        
        cv2.imshow("Student 3 - Depth Analysis", depth_color)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = DepthNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()
