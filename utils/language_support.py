import json
import os
from typing import Dict, Any

class LanguageSupport:
    """
    Multi-language support for Indian traffic management system
    Supports Hindi, English, Tamil, Bengali, Marathi, Gujarati
    """
    
    def __init__(self):
        self.current_language = 'english'
        self.supported_languages = {
            'english': 'English',
            'hindi': 'हिंदी',
            'tamil': 'தமிழ்',
            'bengali': 'বাংলা',
            'marathi': 'मराठी',
            'gujarati': 'ગુજરાતી'
        }
        
        # Traffic management translations
        self.translations = self._load_translations()
    
    def _load_translations(self) -> Dict[str, Dict[str, str]]:
        """Load all language translations"""
        return {
            # Navigation and Menu Items
            'live_traffic_monitor': {
                'english': 'Live Traffic Monitor',
                'hindi': 'लाइव ट्रैफिक मॉनिटर',
                'tamil': 'நேரடி போக்குவரத்து கண்காணிப்பு',
                'bengali': 'লাইভ ট্রাফিক মনিটর',
                'marathi': 'लाइव्ह ट्राफिक मॉनिटर',
                'gujarati': 'લાઇવ ટ્રાફિક મોનિટર'
            },
            'traffic_dashboard': {
                'english': 'Traffic Dashboard',
                'hindi': 'ट्रैफिक डैशबोर्ड',
                'tamil': 'போக்குவரத்து டாஷ்போர்டு',
                'bengali': 'ট্রাফিক ড্যাশবোর্ড',
                'marathi': 'ट्राफिक डॅशबोर्ड',
                'gujarati': 'ટ્રાફિક ડેશબોર્ડ'
            },
            'violations': {
                'english': 'Violations',
                'hindi': 'उल्लंघन',
                'tamil': 'மீறல்கள்',
                'bengali': 'লঙ্ঘন',
                'marathi': 'उल्लंघन',
                'gujarati': 'ઉલ્લંઘન'
            },
            'analytics': {
                'english': 'Analytics',
                'hindi': 'विश्लेषण',
                'tamil': 'பகுப்பாய்வு',
                'bengali': 'বিশ্লেষণ',
                'marathi': 'विश्लेषण',
                'gujarati': 'વિશ્લેષણ'
            },
            'system_control': {
                'english': 'System Control',
                'hindi': 'सिस्टम नियंत्रण',
                'tamil': 'கணினி கட்டுப்பாடு',
                'bengali': 'সিস্টেম নিয়ন্ত্রণ',
                'marathi': 'सिस्टम नियंत्रण',
                'gujarati': 'સિસ્ટમ નિયંત્રણ'
            },
            
            # Traffic Signals
            'green_signal': {
                'english': 'Green Signal',
                'hindi': 'हरी बत्ती',
                'tamil': 'பச்சை விளக்கு',
                'bengali': 'সবুজ সংকেত',
                'marathi': 'हिरवा दिवा',
                'gujarati': 'લીલો સિગ્નલ'
            },
            'red_signal': {
                'english': 'Red Signal',
                'hindi': 'लाल बत्ती',
                'tamil': 'சிவப்பு விளக்கு',
                'bengali': 'লাল সংকেত',
                'marathi': 'लाल दिवा',
                'gujarati': 'લાલ સિગ્નલ'
            },
            'yellow_signal': {
                'english': 'Yellow Signal',
                'hindi': 'पीली बत्ती',
                'tamil': 'மஞ்சள் விளக்கு',
                'bengali': 'হলুদ সংকেত',
                'marathi': 'पिवळा दिवा',
                'gujarati': 'પીળો સિગ્નલ'
            },
            
            # Vehicle Types
            'car': {
                'english': 'Car',
                'hindi': 'कार',
                'tamil': 'கார்',
                'bengali': 'গাড়ি',
                'marathi': 'कार',
                'gujarati': 'કાર'
            },
            'motorcycle': {
                'english': 'Motorcycle',
                'hindi': 'मोटरसाइकिल',
                'tamil': 'மோட்டார் சைக்கிள்',
                'bengali': 'মোটরসাইকেল',
                'marathi': 'मोटरसायकल',
                'gujarati': 'મોટરસાઇકલ'
            },
            'auto_rickshaw': {
                'english': 'Auto-Rickshaw',
                'hindi': 'ऑटो-रिक्शा',
                'tamil': 'ஆட்டோ-ரிக்ஷா',
                'bengali': 'অটো-রিকশা',
                'marathi': 'ऑटो-रिक्षा',
                'gujarati': 'ઓટો-રિક્ષા'
            },
            'bus': {
                'english': 'Bus',
                'hindi': 'बस',
                'tamil': 'பேருந்து',
                'bengali': 'বাস',
                'marathi': 'बस',
                'gujarati': 'બસ'
            },
            'truck': {
                'english': 'Truck',
                'hindi': 'ट्रक',
                'tamil': 'லாரி',
                'bengali': 'ট্রাক',
                'marathi': 'ट्रक',
                'gujarati': 'ટ્રક'
            },
            
            # Violation Types
            'red_light_violation': {
                'english': 'Red Light Violation',
                'hindi': 'लाल बत्ती का उल्लंघन',
                'tamil': 'சிவப்பு விளக்கு மீறல்',
                'bengali': 'লাল বাতি লঙ্ঘন',
                'marathi': 'लाल दिव्याचे उल्लंघन',
                'gujarati': 'લાલ લાઇટ ઉલ્લંઘન'
            },
            'no_helmet_violation': {
                'english': 'No Helmet Violation',
                'hindi': 'हेलमेट नहीं पहनने का उल्लंघन',
                'tamil': 'தலைக்கவசம் இல்லாத மீறல்',
                'bengali': 'হেলমেট না পরার লঙ্ঘন',
                'marathi': 'हेल्मेट न घातल्याचे उल्लंघन',
                'gujarati': 'હેલ્મેટ ન પહેરવાનું ઉલ્લંઘન'
            },
            'speed_violation': {
                'english': 'Speed Limit Violation',
                'hindi': 'गति सीमा का उल्लंघन',
                'tamil': 'வேக வரம்பு மீறல்',
                'bengali': 'গতিসীমা লঙ্ঘন',
                'marathi': 'वेग मर्यादेचे उल्लंघन',
                'gujarati': 'સ્પીડ લિમિટ ઉલ્લંઘન'
            },
            'wrong_lane_violation': {
                'english': 'Wrong Lane Usage',
                'hindi': 'गलत लेन का उपयोग',
                'tamil': 'தவறான பாதை பயன்பாடு',
                'bengali': 'ভুল লেন ব্যবহার',
                'marathi': 'चुकीचा लेन वापर',
                'gujarati': 'ખોટી લેનનો ઉપયોગ'
            },
            'triple_riding_violation': {
                'english': 'Triple Riding Violation',
                'hindi': 'तीन लोगों की सवारी का उल्लंघन',
                'tamil': 'மூன்று பேர் பயணம் மீறல்',
                'bengali': 'তিনজন চড়ার লঙ্ঘন',
                'marathi': 'तिघांची सवारी उल्लंघन',
                'gujarati': 'ત્રણ લોકોની સવારી ઉલ્લંઘન'
            },
            
            # Emergency Vehicles
            'ambulance': {
                'english': 'Ambulance',
                'hindi': 'एम्बुलेंस',
                'tamil': 'ஆம்புலன்ஸ்',
                'bengali': 'অ্যাম্বুলেন্স',
                'marathi': 'रुग्णवाहिका',
                'gujarati': 'એમ્બ્યુલન્સ'
            },
            'fire_truck': {
                'english': 'Fire Truck',
                'hindi': 'दमकल गाड़ी',
                'tamil': 'தீயணைப்பு வாகனம்',
                'bengali': 'ফায়ার ইঞ্জিন',
                'marathi': 'अग्निशमन गाडी',
                'gujarati': 'ફાયર ટ્રક'
            },
            'police_vehicle': {
                'english': 'Police Vehicle',
                'hindi': 'पुलिस वाहन',
                'tamil': 'காவல்துறை வாகனம்',
                'bengali': 'পুলিশ গাড়ি',
                'marathi': 'पोलीस वाहन',
                'gujarati': 'પોલીસ વાહન'
            },
            
            # Weather Conditions
            'clear_weather': {
                'english': 'Clear Weather',
                'hindi': 'साफ मौसम',
                'tamil': 'தெளிவான வானிலை',
                'bengali': 'পরিষ্কার আবহাওয়া',
                'marathi': 'स्वच्छ हवामान',
                'gujarati': 'સ્વચ્છ હવામાન'
            },
            'rain': {
                'english': 'Rain',
                'hindi': 'बारिश',
                'tamil': 'மழை',
                'bengali': 'বৃষ্টি',
                'marathi': 'पाऊस',
                'gujarati': 'વરસાદ'
            },
            'fog': {
                'english': 'Fog',
                'hindi': 'कोहरा',
                'tamil': 'மூடுபனி',
                'bengali': 'কুয়াশা',
                'marathi': 'धुके',
                'gujarati': 'ધુમ્મસ'
            },
            'dust_storm': {
                'english': 'Dust Storm',
                'hindi': 'धूल भरी आंधी',
                'tamil': 'தூசி புயல்',
                'bengali': 'ধুলো ঝড়',
                'marathi': 'धूळ वादळ',
                'gujarati': 'ધૂળના તોફાન'
            },
            
            # Traffic Density
            'light_traffic': {
                'english': 'Light Traffic',
                'hindi': 'हल्का ट्रैफिक',
                'tamil': 'குறைந்த போக்குவரத்து',
                'bengali': 'হালকা ট্রাফিক',
                'marathi': 'हलका रहदारी',
                'gujarati': 'ઓછો ટ્રાફિક'
            },
            'moderate_traffic': {
                'english': 'Moderate Traffic',
                'hindi': 'मध्यम ट्रैफिक',
                'tamil': 'மிதமான போக்குவரத்து',
                'bengali': 'মাঝারি ট্রাফিক',
                'marathi': 'मध्यम रहदारी',
                'gujarati': 'મધ્યમ ટ્રાફિક'
            },
            'heavy_traffic': {
                'english': 'Heavy Traffic',
                'hindi': 'भारी ट्रैफिक',
                'tamil': 'அதிக போக்குவரத்து',
                'bengali': 'ভারী ট্রাফিক',
                'marathi': 'जड रहदारी',
                'gujarati': 'ભારે ટ્રાફિક'
            },
            
            # System Status
            'system_active': {
                'english': 'System Active',
                'hindi': 'सिस्टम सक्रिय',
                'tamil': 'கணினி செயலில்',
                'bengali': 'সিস্টেম সক্রিয়',
                'marathi': 'सिस्टम सक्रिय',
                'gujarati': 'સિસ્ટમ સક્રિય'
            },
            'emergency_override': {
                'english': 'Emergency Override',
                'hindi': 'आपातकालीन ओवरराइड',
                'tamil': 'அவசர மேலெழுதல்',
                'bengali': 'জরুরি ওভাররাইড',
                'marathi': 'आणीबाणी ओव्हरराइड',
                'gujarati': 'કટોકટી ઓવરરાઇડ'
            },
            
            # Fine Amounts (Indian Rupees)
            'fine_amount': {
                'english': 'Fine Amount: ₹',
                'hindi': 'जुर्माना राशि: ₹',
                'tamil': 'அபராத தொகை: ₹',
                'bengali': 'জরিমানার পরিমাণ: ₹',
                'marathi': 'दंडाची रक्कम: ₹',
                'gujarati': 'દંડની રકમ: ₹'
            },
            
            # Directions
            'north': {
                'english': 'North',
                'hindi': 'उत्तर',
                'tamil': 'வடக்கு',
                'bengali': 'উত্তর',
                'marathi': 'उत्तर',
                'gujarati': 'ઉત્તર'
            },
            'south': {
                'english': 'South',
                'hindi': 'दक्षिण',
                'tamil': 'தெற்கு',
                'bengali': 'দক্ষিণ',
                'marathi': 'दक्षिण',
                'gujarati': 'દક્ષિણ'
            },
            'east': {
                'english': 'East',
                'hindi': 'पूर्व',
                'tamil': 'கிழக்கு',
                'bengali': 'পূর্ব',
                'marathi': 'पूर्व',
                'gujarati': 'પૂર્વ'
            },
            'west': {
                'english': 'West',
                'hindi': 'पश्चिम',
                'tamil': 'மேற்கு',
                'bengali': 'পশ্চিম',
                'marathi': 'पश्चिम',
                'gujarati': 'પશ્ચિમ'
            },
            
            # Common Actions
            'start': {
                'english': 'Start',
                'hindi': 'शुरू करें',
                'tamil': 'தொடங்கு',
                'bengali': 'শুরু',
                'marathi': 'सुरू करा',
                'gujarati': 'શરૂ કરો'
            },
            'stop': {
                'english': 'Stop',
                'hindi': 'रोकें',
                'tamil': 'நிறுத்து',
                'bengali': 'থামো',
                'marathi': 'थांबा',
                'gujarati': 'બંધ કરો'
            },
            'settings': {
                'english': 'Settings',
                'hindi': 'सेटिंग्स',
                'tamil': 'அமைப்புகள்',
                'bengali': 'সেটিংস',
                'marathi': 'सेटिंग्ज',
                'gujarati': 'સેટિંગ્સ'
            },
            
            # Units and Measurements
            'vehicles_per_minute': {
                'english': 'vehicles/min',
                'hindi': 'वाहन/मिनट',
                'tamil': 'வாகனங்கள்/நிமிடம்',
                'bengali': 'গাড়ি/মিনিট',
                'marathi': 'वाहने/मिनिट',
                'gujarati': 'વાહનો/મિનિટ'
            },
            'kmph': {
                'english': 'km/h',
                'hindi': 'किमी/घंटा',
                'tamil': 'கி.மீ/மணி',
                'bengali': 'কিমি/ঘন্টা',
                'marathi': 'किमी/तास',
                'gujarati': 'કિમી/કલાક'
            },
            
            # Status Messages
            'camera_feed_active': {
                'english': 'Camera Feed Active',
                'hindi': 'कैमरा फीड सक्रिय',
                'tamil': 'கேமரா ஊட்டம் செயலில்',
                'bengali': 'ক্যামেরা ফিড সক্রিয়',
                'marathi': 'कॅमेरा फीड सक्रिय',
                'gujarati': 'કેમેરા ફીડ સક્રિય'
            },
            'processing_data': {
                'english': 'Processing real-time traffic data...',
                'hindi': 'वास्तविक समय ट्रैफिक डेटा प्रोसेसिंग...',
                'tamil': 'நேரடி போக்குவரத்து தரவை செயலாக்குகிறது...',
                'bengali': 'রিয়েল-টাইম ট্রাফিক ডেটা প্রক্রিয়াকরণ...',
                'marathi': 'रिअल-टाइम ट्रॅफिक डेटा प्रक्रिया...',
                'gujarati': 'રીઅલ-ટાઇમ ટ્રાફિક ડેટા પ્રોસેસિંગ...'
            }
        }
    
    def get_text(self, key: str, language: str = None) -> str:
        """Get translated text for a given key"""
        if language is None:
            language = self.current_language
        
        if key in self.translations:
            return self.translations[key].get(language, self.translations[key].get('english', key))
        
        return key  # Return key if translation not found
    
    def set_language(self, language: str) -> bool:
        """Set the current language"""
        if language in self.supported_languages:
            self.current_language = language
            return True
        return False
    
    def get_current_language(self) -> str:
        """Get current language"""
        return self.current_language
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return self.supported_languages.copy()
    
    def translate_violation_message(self, violation_type: str, details: Dict[str, Any] = None) -> str:
        """Generate localized violation message"""
        base_message = self.get_text(f"{violation_type}_violation")
        
        if details:
            if violation_type == 'speed_violation' and 'speed' in details and 'speed_limit' in details:
                if self.current_language == 'hindi':
                    return f"{base_message}: {details['speed']} किमी/घंटा (सीमा: {details['speed_limit']} किमी/घंटा)"
                elif self.current_language == 'tamil':
                    return f"{base_message}: {details['speed']} கி.மீ/மணி (வரம்பு: {details['speed_limit']} கி.மீ/மணி)"
                elif self.current_language == 'bengali':
                    return f"{base_message}: {details['speed']} কিমি/ঘন্টা (সীমা: {details['speed_limit']} কিমি/ঘন্টা)"
                elif self.current_language == 'marathi':
                    return f"{base_message}: {details['speed']} किमी/तास (मर्यादा: {details['speed_limit']} किमी/तास)"
                elif self.current_language == 'gujarati':
                    return f"{base_message}: {details['speed']} કિમી/કલાક (મર્યાદા: {details['speed_limit']} કિમી/કલાક)"
                else:
                    return f"{base_message}: {details['speed']} km/h (Limit: {details['speed_limit']} km/h)"
            
            elif violation_type == 'triple_riding_violation' and 'rider_count' in details:
                if self.current_language == 'hindi':
                    return f"{base_message} ({details['rider_count']} सवार)"
                elif self.current_language == 'tamil':
                    return f"{base_message} ({details['rider_count']} பயணிகள்)"
                elif self.current_language == 'bengali':
                    return f"{base_message} ({details['rider_count']} যাত্রী)"
                elif self.current_language == 'marathi':
                    return f"{base_message} ({details['rider_count']} प्रवासी)"
                elif self.current_language == 'gujarati':
                    return f"{base_message} ({details['rider_count']} મુસાફરો)"
                else:
                    return f"{base_message} ({details['rider_count']} riders)"
        
        return base_message
    
    def get_fine_message(self, fine_amount: int) -> str:
        """Get localized fine amount message"""
        fine_text = self.get_text('fine_amount')
        return f"{fine_text}{fine_amount:,}"
    
    def get_traffic_density_text(self, density_percentage: float) -> str:
        """Get localized traffic density description"""
        if density_percentage > 80:
            return self.get_text('heavy_traffic')
        elif density_percentage > 40:
            return self.get_text('moderate_traffic')
        else:
            return self.get_text('light_traffic')
    
    def get_weather_text(self, weather_condition: str) -> str:
        """Get localized weather condition text"""
        weather_key = weather_condition.replace(' ', '_').lower()
        if weather_condition == 'clear':
            return self.get_text('clear_weather')
        else:
            return self.get_text(weather_key)
    
    def get_direction_text(self, direction: str) -> str:
        """Get localized direction text"""
        return self.get_text(direction.lower())
    
    def get_vehicle_type_text(self, vehicle_type: str) -> str:
        """Get localized vehicle type text"""
        return self.get_text(vehicle_type.lower())
    
    def get_emergency_vehicle_text(self, emergency_type: str) -> str:
        """Get localized emergency vehicle text"""
        if emergency_type == 'fire_truck':
            return self.get_text('fire_truck')
        elif emergency_type == 'police':
            return self.get_text('police_vehicle')
        else:
            return self.get_text(emergency_type)
    
    def format_time_remaining(self, seconds: int) -> str:
        """Format time remaining in localized format"""
        if self.current_language == 'hindi':
            return f"{seconds} सेकंड"
        elif self.current_language == 'tamil':
            return f"{seconds} விநாடிகள்"
        elif self.current_language == 'bengali':
            return f"{seconds} সেকেন্ড"
        elif self.current_language == 'marathi':
            return f"{seconds} सेकंद"
        elif self.current_language == 'gujarati':
            return f"{seconds} સેકન્ડ"
        else:
            return f"{seconds}s"
    
    def get_signal_state_text(self, state: str) -> str:
        """Get localized signal state text"""
        return self.get_text(f"{state}_signal")
    
    def get_rtl_languages(self) -> list:
        """Get list of right-to-left languages (none in current supported set)"""
        return []  # None of the supported Indian languages are RTL
    
    def is_rtl_language(self, language: str = None) -> bool:
        """Check if language is right-to-left"""
        if language is None:
            language = self.current_language
        return language in self.get_rtl_languages()
    
    def get_number_format(self, number: float, decimal_places: int = 1) -> str:
        """Format numbers according to Indian number system"""
        # Indian number system uses lakhs and crores
        if number >= 10000000:  # 1 crore
            crores = number / 10000000
            if self.current_language == 'hindi':
                return f"{crores:.{decimal_places}f} करोड़"
            elif self.current_language in ['tamil', 'bengali', 'marathi', 'gujarati']:
                return f"{crores:.{decimal_places}f} কোটি" if self.current_language == 'bengali' else f"{crores:.{decimal_places}f} crores"
            else:
                return f"{crores:.{decimal_places}f} crores"
        elif number >= 100000:  # 1 lakh
            lakhs = number / 100000
            if self.current_language == 'hindi':
                return f"{lakhs:.{decimal_places}f} लाख"
            elif self.current_language in ['tamil', 'bengali', 'marathi', 'gujarati']:
                return f"{lakhs:.{decimal_places}f} লাখ" if self.current_language == 'bengali' else f"{lakhs:.{decimal_places}f} lakhs"
            else:
                return f"{lakhs:.{decimal_places}f} lakhs"
        else:
            return f"{number:,.{decimal_places}f}"
    
    def get_language_statistics(self) -> Dict[str, Any]:
        """Get language support statistics"""
        return {
            'total_supported_languages': len(self.supported_languages),
            'current_language': self.current_language,
            'total_translations': len(self.translations),
            'rtl_support': len(self.get_rtl_languages()) > 0,
            'indian_languages_count': len(self.supported_languages) - 1,  # Excluding English
            'number_system': 'Indian (Lakhs/Crores)'
        }
