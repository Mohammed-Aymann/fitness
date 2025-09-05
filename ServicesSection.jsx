import React from 'react';
import { Video, FileText, Apple, Users } from 'lucide-react';

const ServicesSection = () => {
  const services = [
    {
      icon: <Video size={32} />,
      title: "جلسات تدريب شخصية أونلاين",
      description: "جلسات تدريب مباشرة عبر الفيديو مع متابعة شخصية لكل تمرين",
      features: ["تدريب مباشر 1:1", "تصحيح الأداء الفوري", "برامج مخصصة"]
    },
    {
      icon: <FileText size={32} />,
      title: "خطط وبرامج التمارين",
      description: "برامج تدريبية شاملة مصممة خصيصاً لأهدافك ومستوى لياقتك",
      features: ["برامج مدروسة علمياً", "تحديث دوري للبرنامج", "فيديوهات توضيحية"]
    },
    {
      icon: <Apple size={32} />,
      title: "تدريب التغذية",
      description: "خطط غذائية متوازنة تدعم أهدافك التدريبية وتحسن أدائك",
      features: ["وجبات متوازنة", "حساب السعرات", "وصفات صحية"]
    }
  ];

  return (
    <section id="services" className="services-section">
      <div className="container">
        <div className="section-header">
          <h2 className="display-medium animated fadeIn">خدماتنا المتميزة</h2>
          <p className="body-large animated fadeIn delay-200ms">
            اختر الخدمة المناسبة لك وابدأ رحلة التحول اليوم
          </p>
        </div>

        <div className="services-grid">
          {services.map((service, index) => (
            <div 
              key={index} 
              className={`network-card service-card animated fadeIn delay-${(index + 1) * 100}ms`}
            >
              <div className="service-icon">{service.icon}</div>
              <h3 className="network-card-title">{service.title}</h3>
              <p className="network-card-content">{service.description}</p>
              <ul className="service-features">
                {service.features.map((feature, featureIndex) => (
                  <li key={featureIndex} className="feature-item">
                    {feature}
                  </li>
                ))}
              </ul>
              <button className="btn-secondary service-btn">
                تعرف على المزيد
              </button>
            </div>
          ))}
        </div>

        <div className="services-cta animated fadeIn delay-600ms">
          <div className="cta-content">
            <h3 className="heading-2">مستعد لبدء رحلتك؟</h3>
            <p className="body-large">
              احجز استشارة مجانية لنناقش أهدافك ونختار البرنامج الأنسب لك
            </p>
            <button className="btn-primary btn-cta">
              احجز استشارة مجانية
            </button>
          </div>
        </div>
      </div>
    </section>
  );
};

export default ServicesSection;