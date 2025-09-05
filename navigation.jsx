import React, { useState } from 'react';
import { Menu, X } from 'lucide-react';

const Navigation = () => {
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const scrollToSection = (sectionId) => {
    const element = document.getElementById(sectionId);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' });
    }
    setIsMenuOpen(false);
  };

  return (
    <header className="network-header">
      <div className="nav-wrapper">
        <a href="#home" className="network-logo" onClick={() => scrollToSection('home')}>
          المدرب عمرو صلاح الدين
        </a>
        
        <nav className="network-nav">
          <button 
            className="network-nav-link" 
            onClick={() => scrollToSection('about')}
          >
            عن المدرب
          </button>
          <button 
            className="network-nav-link" 
            onClick={() => scrollToSection('services')}
          >
            الخدمات
          </button>
          <button 
            className="network-nav-link" 
            onClick={() => scrollToSection('testimonials')}
          >
            آراء العملاء
          </button>
          <button 
            className="network-nav-link" 
            onClick={() => scrollToSection('pricing')}
          >
            الأسعار
          </button>
          <button 
            className="network-nav-link" 
            onClick={() => scrollToSection('contact')}
          >
            تواصل معنا
          </button>
        </nav>

        <button 
          className="mobile-menu-toggle"
          onClick={() => setIsMenuOpen(!isMenuOpen)}
        >
          {isMenuOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </div>

      {isMenuOpen && (
        <div className="mobile-menu">
          <button onClick={() => scrollToSection('about')}>عن المدرب</button>
          <button onClick={() => scrollToSection('services')}>الخدمات</button>
          <button onClick={() => scrollToSection('testimonials')}>آراء العملاء</button>
          <button onClick={() => scrollToSection('pricing')}>الأسعار</button>
          <button onClick={() => scrollToSection('contact')}>تواصل معنا</button>
        </div>
      )}
    </header>
  );
};

export default Navigation;