import React, { useState } from 'react';
import { Star, ChevronLeft, ChevronRight } from 'lucide-react';

const TestimonialsSection = () => {
  const testimonials = [
    {
      name: "أحمد محمد",
      age: "28 سنة",
      program: "برنامج تحويل الجسم",
      rating: 5,
      text: "خسرت 15 كيلو في 3 شهور مع المدرب عمرو. البرنامج كان مدروس جداً والمتابعة ممتازة. أنصح أي حد عايز يغير شكل جسمه يتدرب معاه.",
      result: "خسارة 15 كيلو في 3 شهور",
      before: "85 كيلو",
      after: "70 كيلو"
    },
    {
      name: "فاطمة علي",
      age: "35 سنة", 
      program: "اللياقة للمبتدئين",
      rating: 5,
      text: "كنت خايفة من الجيم والتمارين، بس المدرب عمرو خلاني أحب الرياضة. التدريب الأونلاين مريح جداً وقدرت أتدرب من البيت براحتي.",
      result: "تحسن في اللياقة وثقة بالنفس",
      before: "مبتدئة تماماً",
      after: "مستوى متوسط"
    },
    {
      name: "محمود سامي",
      age: "42 سنة",
      program: "تدريب الأداء الرياضي", 
      rating: 5,
      text: "كوتش عمرو محترف جداً في شغله. ساعدني أحسن أدائي في كرة القدم وزود قوتي وسرعتي. التمارين كانت مفيدة جداً.",
      result: "تحسن كبير في الأداء الرياضي",
      before: "أداء عادي",
      after: "أداء احترافي"
    }
  ];

  const [currentTestimonial, setCurrentTestimonial] = useState(0);

  const nextTestimonial = () => {
    setCurrentTestimonial((prev) => (prev + 1) % testimonials.length);
  };

  const prevTestimonial = () => {
    setCurrentTestimonial((prev) => (prev - 1 + testimonials.length) % testimonials.length);
  };

  const renderStars = (rating) => {
    return Array.from({ length: 5 }, (_, index) => (
      <Star 
        key={index} 
        size={20} 
        className={index < rating ? 'star-filled' : 'star-empty'} 
      />
    ));
  };

  return (
    <section id="testimonials" className="testimonials-section">
      <div className="container">
        <div className="section-header">
          <h2 className="display-medium animated fadeIn">آراء عملائنا</h2>
          <p className="body-large animated fadeIn delay-200ms">
            اقرأ قصص النجاح الحقيقية من عملائنا الذين حققوا أهدافهم
          </p>
        </div>

        <div className="testimonials-container">
          <div className="testimonial-card network-card animated fadeIn">
            <div className="testimonial-header">
              <div className="client-info">
                <h4 className="client-name">{testimonials[currentTestimonial].name}</h4>
                <span className="client-age">{testimonials[currentTestimonial].age}</span>
                <span className="client-program">{testimonials[currentTestimonial].program}</span>
              </div>
              <div className="rating">
                {renderStars(testimonials[currentTestimonial].rating)}
              </div>
            </div>
            
            <blockquote className="testimonial-text">
              "{testimonials[currentTestimonial].text}"
            </blockquote>

            <div className="testimonial-results">
              <div className="result-item">
                <span className="result-label">النتيجة:</span>
                <span className="result-value">{testimonials[currentTestimonial].result}</span>
              </div>
              <div className="before-after">
                <div className="metric">
                  <span className="metric-label">قبل:</span>
                  <span className="metric-value">{testimonials[currentTestimonial].before}</span>
                </div>
                <div className="metric">
                  <span className="metric-label">بعد:</span>
                  <span className="metric-value highlight">{testimonials[currentTestimonial].after}</span>
                </div>
              </div>
            </div>
          </div>

          <div className="testimonial-navigation">
            <button className="nav-btn" onClick={prevTestimonial}>
              <ChevronRight size={24} />
            </button>
            <div className="testimonial-dots">
              {testimonials.map((_, index) => (
                <button
                  key={index}
                  className={`dot ${index === currentTestimonial ? 'active' : ''}`}
                  onClick={() => setCurrentTestimonial(index)}
                />
              ))}
            </div>
            <button className="nav-btn" onClick={nextTestimonial}>
              <ChevronLeft size={24} />
            </button>
          </div>
        </div>
      </div>
    </section>
  );
};

export default TestimonialsSection;