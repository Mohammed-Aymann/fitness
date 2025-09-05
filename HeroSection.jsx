import React from 'react';
import { Phone, MessageCircle, Dumbbell } from 'lucide-react';

const HeroSection = () => {
  const scrollToSection = (sectionId) => {
    const element = document.getElementById(sectionId);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' });
    }
  };

  return (
    <section id="home" className="hero-section">
      <div className="container">
        <div className="hero-content">
          <div className="hero-text">
            <h1 className="display-large animated fadeIn">
              تحويل جسمك،
              <br />
              <span className="text-highlight">تغيير حياتك</span>
            </h1>
            <p className="body-large animated fadeIn delay-200ms">
              مع المدرب عمرو صلاح الدين، احصل على برامج تدريب شخصية مصممة خصيصاً لأهدافك. 
              تدريب أونلاين احترافي يناسب جدولك ويحقق نتائج حقيقية.
            </p>

            <div className="hero-actions animated fadeIn delay-500ms">
              <button 
                className="btn-primary btn-cta"
                onClick={() => scrollToSection('contact')}
              >
                ابدأ رحلتك الآن
              </button>
              <a href="tel:01001230782" className="btn-secondary">
                <Phone size={18} />
                اتصل الآن
              </a>
            </div>
          </div>
          <div className="hero-visual animated fadeIn delay-200ms">
            <div className="hero-card">
              <Dumbbell size={48} className="hero-icon" />
              <h3 className="heading-3">تدريب شخصي أونلاين</h3>
              <p className="body-medium">برامج مخصصة تناسب مستواك وأهدافك</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default HeroSection;