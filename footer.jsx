import React from 'react';
import { Phone, MessageCircle, Mail, Dumbbell, Heart } from 'lucide-react';

const Footer = () => {
  const scrollToSection = (sectionId) => {
    const element = document.getElementById(sectionId);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' });
    }
  };

  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-content">
          <div className="footer-section">
            <div className="footer-logo">
              <Dumbbell className="logo-icon" />
              <span className="logo-text">المدرب عمرو صلاح الدين</span>
            </div>
            <p className="footer-description">
              مدربك المعتمد للوصول لأفضل نسخة من نفسك. تدريب شخصي وتغذية احترافية أونلاين.
            </p>
            <div className="footer-contact">
              <a href="tel:01001230782" className="footer-contact-item">
                <Phone size={16} />
                <span>01001230782</span>
              </a>
              <a href="https://wa.me/201001230782" className="footer-contact-item" target="_blank" rel="noopener noreferrer">
                <MessageCircle size={16} />
                <span>واتساب</span>
              </a>
              <a href="mailto:amr.coach@example.com" className="footer-contact-item">
                <Mail size={16} />
                <span>amr.coach@example.com</span>
              </a>
            </div>
          </div>

          <div className="footer-section">
            <h4 className="footer-title">روابط سريعة</h4>
            <ul className="footer-links">
              <li><button onClick={() => scrollToSection('home')}>الرئيسية</button></li>
              <li><button onClick={() => scrollToSection('about')}>عن المدرب</button></li>
              <li><button onClick={() => scrollToSection('services')}>الخدمات</button></li>
              <li><button onClick={() => scrollToSection('testimonials')}>آراء العملاء</button></li>
              <li><button onClick={() => scrollToSection('pricing')}>الأسعار</button></li>
            </ul>
          </div>

          <div className="footer-section">
            <h4 className="footer-title">خدماتنا</h4>
            <ul className="footer-links">
              <li>تدريب شخصي أونلاين</li>
              <li>برامج التمارين</li>
              <li>استشارات التغذية</li>
              <li>حصص جماعية</li>
              <li>متابعة مستمرة</li>
            </ul>
          </div>

          <div className="footer-section">
            <h4 className="footer-title">معلومات مهمة</h4>
            <ul className="footer-links">
              <li>ساعات العمل: 8 ص - 10 م</li>
              <li>استشارة مجانية للجدد</li>
              <li>دعم 24/7 عبر الواتساب</li>
              <li>ضمان النتائج</li>
              <li>خصوصية البيانات</li>
            </ul>
          </div>
        </div>

        <div className="footer-bottom">
          <div className="footer-copyright">
            <p>
              © 2025 المدرب عمرو صلاح الدين. جميع الحقوق محفوظة.
            </p>
            <p className="made-with-love">
              صُنع بـ <Heart size={14} className="heart-icon" /> للمدرب عمرو صلاح الدين
            </p>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;