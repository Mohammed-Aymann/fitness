import React from 'react';
import { Check, Crown, Zap } from 'lucide-react';

const PricingSection = () => {
  const pricingPlans = [
    {
      name: "الباقة الأساسية",
      price: "300",
      period: "شهرياً",
      icon: <Zap size={32} />,
      description: "مثالية للمبتدئين الذين يريدون البدء",
      features: [
        "برنامج تدريبي مخصص",
        "خطة غذائية أساسية", 
        "متابعة أسبوعية",
        "دعم عبر الواتساب",
        "فيديوهات توضيحية للتمارين"
      ],
      popular: false
    },
    {
      name: "الباقة المتقدمة", 
      price: "500",
      period: "شهرياً",
      icon: <Crown size={32} />,
      description: "الأكثر شعبية للحصول على نتائج سريعة",
      features: [
        "كل مميزات الباقة الأساسية",
        "جلسات تدريب أونلاين (2 في الأسبوع)",
        "خطة غذائية متقدمة",
        "متابعة يومية",
        "تحديث البرنامج شهرياً",
        "تقييم شامل للجسم"
      ],
      popular: true
    },
    {
      name: "الباقة الشاملة",
      price: "800", 
      period: "شهرياً",
      icon: <Crown size={32} />,
      description: "التحول الكامل مع متابعة مكثفة",
      features: [
        "كل مميزات الباقة المتقدمة",
        "جلسات يومية (5 أيام في الأسبوع)",
        "برنامج غذائي شامل مع الوصفات",
        "متابعة على مدار الساعة",
        "جلسات تحفيز نفسي",
        "برنامج مكملات غذائية",
        "ضمان النتائج"
      ],
      popular: false
    }
  ];

  return (
    <section id="pricing" className="pricing-section">
      <div className="container">
        <div className="section-header">
          <h2 className="display-medium animated fadeIn">خطط الأسعار</h2>
          <p className="body-large animated fadeIn delay-200ms">
            اختر الباقة التي تناسب أهدافك وميزانيتك
          </p>
        </div>

        <div className="pricing-grid">
          {pricingPlans.map((plan, index) => (
            <div 
              key={index}
              className={`pricing-card network-card animated fadeIn delay-${(index + 1) * 100}ms ${plan.popular ? 'popular' : ''}`}
            >
              {plan.popular && (
                <div className="popular-badge">
                  الأكثر شعبية
                </div>
              )}
              
              <div className="plan-header">
                <div className="plan-icon">{plan.icon}</div>
                <h3 className="plan-name">{plan.name}</h3>
                <p className="plan-description">{plan.description}</p>
              </div>

              <div className="plan-price">
                <span className="price-amount">{plan.price}</span>
                <span className="price-currency">جنيه</span>
                <span className="price-period">/{plan.period}</span>
              </div>

              <ul className="plan-features">
                {plan.features.map((feature, featureIndex) => (
                  <li key={featureIndex} className="feature-item">
                    <Check size={16} className="check-icon" />
                    <span>{feature}</span>
                  </li>
                ))}
              </ul>

              <button className={plan.popular ? "btn-primary btn-cta" : "btn-secondary"}>
                اختر هذه الباقة
              </button>
            </div>
          ))}
        </div>

        <div className="pricing-note animated fadeIn delay-600ms">
          <p className="body-medium">
            * جميع الباقات تشمل استشارة مجانية في البداية لتحديد أهدافك
            <br />
            * يمكن تخصيص أي باقة حسب احتياجاتك الخاصة
          </p>
        </div>
      </div>
    </section>
  );
};

export default PricingSection;