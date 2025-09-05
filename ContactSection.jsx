import React, { useState } from 'react';
import { Phone, MessageCircle, Mail, MapPin, Send } from 'lucide-react';
import { toast } from 'sonner';

const ContactSection = () => {
  const [formData, setFormData] = useState({
    name: '',
    phone: '',
    email: '',
    goal: '',
    message: ''
  });

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Mock form submission
    toast.success('تم إرسال رسالتك بنجاح! سنتواصل معك قريباً');
    setFormData({
      name: '',
      phone: '', 
      email: '',
      goal: '',
      message: ''
    });
  };

  return (
    <section id="contact" className="contact-section">
      <div className="container">
        <div className="section-header">
          <h2 className="display-medium animated fadeIn">تواصل معنا</h2>
          <p className="body-large animated fadeIn delay-200ms">
            ابدأ رحلة التحول اليوم - نحن هنا لمساعدتك
          </p>
        </div>

        <div className="contact-content">
          <div className="contact-info animated fadeIn">
            <h3 className="heading-2">معلومات التواصل</h3>
            <p className="body-medium">
              تواصل معنا بأي طريقة تناسبك وسنرد عليك في أسرع وقت
            </p>

            <div className="contact-methods">
              <a href="tel:01001230782" className="contact-method">
                <Phone className="method-icon" />
                <div className="method-info">
                  <span className="method-label">هاتف</span>
                  <span className="method-value">01001230782</span>
                </div>
              </a>

              <a href="https://wa.me/201001230782" className="contact-method" target="_blank" rel="noopener noreferrer">
                <MessageCircle className="method-icon" />
                <div className="method-info">
                  <span className="method-label">واتساب</span>
                  <span className="method-value">تواصل سريع</span>
                </div>
              </a>

              <div className="contact-method">
                <Mail className="method-icon" />
                <div className="method-info">
                  <span className="method-label">إيميل</span>
                  <span className="method-value">amr.coach@example.com</span>
                </div>
              </div>

              <div className="contact-method">
                <MapPin className="method-icon" />
                <div className="method-info">
                  <span className="method-label">الموقع</span>
                  <span className="method-value">تدريب أونلاين - في كل مكان</span>
                </div>
              </div>
            </div>

            <div className="working-hours">
              <h4 className="heading-3">ساعات العمل</h4>
              <ul className="hours-list">
                <li>السبت - الخميس: 8:00 ص - 10:00 م</li>
                <li>الجمعة: 2:00 م - 8:00 م</li>
                <li>متوفر للطوارئ على الواتساب</li>
              </ul>
            </div>
          </div>

          <div className="contact-form-container animated fadeIn delay-300ms">
            <div className="network-card">
              <h3 className="heading-2">احجز استشارة مجانية</h3>
              <form onSubmit={handleSubmit} className="contact-form">
                <div className="form-group">
                  <label htmlFor="name">الاسم كامل</label>
                  <input
                    type="text"
                    id="name"
                    name="name"
                    value={formData.name}
                    onChange={handleInputChange}
                    required
                    placeholder="اكتب اسمك كاملاً"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="phone">رقم الهاتف</label>
                  <input
                    type="tel"
                    id="phone"
                    name="phone"
                    value={formData.phone}
                    onChange={handleInputChange}
                    required
                    placeholder="01xxxxxxxxx"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="email">البريد الإلكتروني</label>
                  <input
                    type="email"
                    id="email"
                    name="email"
                    value={formData.email}
                    onChange={handleInputChange}
                    placeholder="your@email.com"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="goal">هدفك الأساسي</label>
                  <select
                    id="goal"
                    name="goal"
                    value={formData.goal}
                    onChange={handleInputChange}
                    required
                  >
                    <option value="">اختر هدفك</option>
                    <option value="weight-loss">خسارة الوزن</option>
                    <option value="muscle-gain">زيادة العضلات</option>
                    <option value="fitness">تحسين اللياقة</option>
                    <option value="performance">تحسين الأداء الرياضي</option>
                    <option value="health">تحسين الصحة العامة</option>
                  </select>
                </div>

                <div className="form-group">
                  <label htmlFor="message">رسالة إضافية</label>
                  <textarea
                    id="message"
                    name="message" 
                    value={formData.message}
                    onChange={handleInputChange}
                    rows={4}
                    placeholder="أخبرنا المزيد عن أهدافك أو أي أسئلة لديك..."
                  />
                </div>

                <button type="submit" className="btn-primary btn-cta submit-btn">
                  <Send size={18} />
                  أرسل الرسالة
                </button>
              </form>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default ContactSection;