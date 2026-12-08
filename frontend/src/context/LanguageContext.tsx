import React, { createContext, useContext, useState, ReactNode } from 'react'

type Language = 'en' | 'hi' | 'kn'

const translations: Record<Language, Record<string, string>> = {
  en: {
    dashboard: 'Dashboard',
    symptoms: 'Symptom Checker',
    image: 'Image Analysis',
    vitals: 'Vital Signs',
    multimodal: 'Full Assessment',
    history: 'Health History',
    chat: 'AI Assistant',
    settings: 'Settings',
    logout: 'Logout',
    welcome: 'Welcome back',
    analyseSymptoms: 'Analyse Symptoms',
    uploadImage: 'Upload Image',
    enterVitals: 'Enter Vital Signs',
    startAssessment: 'Start Full Assessment',
    viewHistory: 'View History',
    urgency: 'Urgency Level',
    low: 'LOW',
    medium: 'MEDIUM',
    high: 'HIGH',
    disclaimer: 'MediSense-AI provides preliminary AI-assisted health information for educational purposes only. It is not a medical diagnosis and does not replace a qualified healthcare professional.',
    emergency: 'For emergencies, contact local emergency services immediately.',
  },
  hi: {
    dashboard: 'डैशबोर्ड',
    symptoms: 'लक्षण जाँच',
    image: 'छवि विश्लेषण',
    vitals: 'महत्वपूर्ण संकेत',
    multimodal: 'पूर्ण मूल्यांकन',
    history: 'स्वास्थ्य इतिहास',
    chat: 'AI सहायक',
    settings: 'सेटिंग्स',
    logout: 'लॉग आउट',
    welcome: 'वापसी पर स्वागत',
    analyseSymptoms: 'लक्षणों का विश्लेषण',
    uploadImage: 'छवि अपलोड करें',
    enterVitals: 'महत्वपूर्ण संकेत दर्ज करें',
    startAssessment: 'पूर्ण मूल्यांकन शुरू करें',
    viewHistory: 'इतिहास देखें',
    urgency: 'तात्कालिकता स्तर',
    low: 'कम',
    medium: 'मध्यम',
    high: 'उच्च',
    disclaimer: 'MediSense-AI केवल शैक्षिक उद्देश्यों के लिए प्रारंभिक AI-सहायता स्वास्थ्य जानकारी प्रदान करता है। यह चिकित्सा निदान नहीं है।',
    emergency: 'आपात स्थिति में, तुरंत स्थानीय आपातकालीन सेवाओं से संपर्क करें।',
  },
  kn: {
    dashboard: 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
    symptoms: 'ರೋಗಲಕ್ಷಣ ತಪಾಸಣೆ',
    image: 'ಚಿತ್ರ ವಿಶ್ಲೇಷಣೆ',
    vitals: 'ಪ್ರಮುಖ ಚಿಹ್ನೆಗಳು',
    multimodal: 'ಸಂಪೂರ್ಣ ಮೌಲ್ಯಮಾಪನ',
    history: 'ಆರೋಗ್ಯ ಇತಿಹಾಸ',
    chat: 'AI ಸಹಾಯಕ',
    settings: 'ಸೆಟ್ಟಿಂಗ್‌ಗಳು',
    logout: 'ಲಾಗ್ ಔಟ್',
    welcome: 'ಮರಳಿ ಸ್ವಾಗತ',
    analyseSymptoms: 'ರೋಗಲಕ್ಷಣ ವಿಶ್ಲೇಷಿಸಿ',
    uploadImage: 'ಚಿತ್ರ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ',
    enterVitals: 'ಪ್ರಮುಖ ಚಿಹ್ನೆಗಳನ್ನು ನಮೂದಿಸಿ',
    startAssessment: 'ಸಂಪೂರ್ಣ ಮೌಲ್ಯಮಾಪನ ಪ್ರಾರಂಭಿಸಿ',
    viewHistory: 'ಇತಿಹಾಸ ವೀಕ್ಷಿಸಿ',
    urgency: 'ತುರ್ತು ಮಟ್ಟ',
    low: 'ಕಡಿಮೆ',
    medium: 'ಮಧ್ಯಮ',
    high: 'ಹೆಚ್ಚು',
    disclaimer: 'MediSense-AI ಕೇವಲ ಶೈಕ್ಷಣಿಕ ಉದ್ದೇಶಗಳಿಗಾಗಿ ಆರಂಭಿಕ AI-ಸಹಾಯಿತ ಆರೋಗ್ಯ ಮಾಹಿತಿಯನ್ನು ಒದಗಿಸುತ್ತದೆ.',
    emergency: 'ತುರ್ತುಸ್ಥಿತಿಗಳಲ್ಲಿ, ತಕ್ಷಣ ಸ್ಥಳೀಯ ತುರ್ತು ಸೇವೆಗಳನ್ನು ಸಂಪರ್ಕಿಸಿ.',
  },
}

interface LangContextType {
  language: Language
  setLanguage: (l: Language) => void
  t: (key: string) => string
}

const LangContext = createContext<LangContextType | undefined>(undefined)

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguage] = useState<Language>(
    (localStorage.getItem('medisense_lang') as Language) || 'en'
  )

  const handleSet = (l: Language) => {
    setLanguage(l)
    localStorage.setItem('medisense_lang', l)
  }

  const t = (key: string): string => translations[language][key] ?? key

  return (
    <LangContext.Provider value={{ language, setLanguage: handleSet, t }}>
      {children}
    </LangContext.Provider>
  )
}

export function useLanguage() {
  const ctx = useContext(LangContext)
  if (!ctx) throw new Error('useLanguage must be used within LanguageProvider')
  return ctx
}
