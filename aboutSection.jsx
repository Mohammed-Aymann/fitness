import React from 'react';
import { Award, Users, Target, Heart } from 'lucide-react';

const AboutSection = () => {
  return (
    <section id="about" className="about-section">
      <div className="container">
        <div className="section-header">
          <h2 className="display-medium animated fadeIn">عن المدرب عمرو صلاح الدين</h2>
          <p className="body-large animated fadeIn delay-200ms">
            مدرب معتمد متخصص في التحول الجسدي والتدريب الشخصي
          </p>
        </div>

        <div className="about-content">
          <div className="about-text animated fadeIn">
            <div className="about-story">
              <h3 className="heading-2">رحلتي في عالم الفتنس</h3>
              <p className="body-medium">
                بدأت رحلتي في عالم اللياقة البدنية منذ أكثر من 5 سنوات، وتخصصت في مساعدة الأشخاص على تحقيق أهدافهم الصحية واللياقية. 
                أؤمن بأن كل شخص يستحق أن يشعر بالثقة والقوة في جسمه، وهذا ما أسعى لتحقيقه مع كل عميل.
              </p>
              <p className="body-medium">
                حصلت على شهادات متعددة في التدريب الشخصي والتغذية الرياضية، وأستمر في تطوير مهاراتي لأقدم أفضل الخدمات لعملائي.
              </p>
            </div>

            <div className="qualifications">
              <h3 className="heading-3">المؤهلات والخبرات</h3>
              <ul className="qualification-list">
                <li>شهادة معتمدة في التدريب الشخصي</li>
                <li>دبلوم في التغذية الرياضية</li>
                <li>خبرة 3+ سنوات في التدريب الأونلاين</li>
                <li>متخصص في برامج تحويل الجسم</li>
              </ul>
            </div>
          </div>

          <div className="about-features">
            <div className="feature-grid">
              <div className="network-card animated fadeIn delay-200ms">
                <Award className="feature-icon" />
                <h4 className="network-card-title">خبرة معتمدة</h4>
                <p className="network-card-content">
                  شهادات دولية معتمدة في التدريب الشخصي والتغذية
                </p>
              </div>

              <div className="network-card animated fadeIn delay-300ms">
                <Users className="feature-icon" />
                <h4 className="network-card-title">نتائج مثبتة</h4>
                <p className="network-card-content">
                  أكثر من 500 عميل حققوا أهدافهم معي
                </p>
              </div>

              <div className="network-card animated fadeIn delay-400ms">
                <Target className="feature-icon" />
                <h4 className="network-card-title">برامج مخصصة</h4>
                <p className="network-card-content">
                  كل برنامج مصمم خصيصاً حسب أهدافك ومستواك
                </p>
              </div>

              <div className="network-card animated fadeIn delay-500ms">
                <Heart className="feature-icon" />
                <h4 className="network-card-title">دعم مستمر</h4>
                <p className="network-card-content">
                  متابعة ودعم 24/7 طوال رحلة التحول
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default AboutSection;