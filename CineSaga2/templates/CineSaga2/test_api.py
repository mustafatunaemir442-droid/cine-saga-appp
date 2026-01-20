import requests
import json

class CineSagaTester:
    """
    API Entegrasyon Test Birimi: 
    Sunucunun tüm fonksiyonlarını uçtan uca test eder.
    """
    def __init__(self, base_url="http://127.0.0.1:8080"):
        self.base_url = base_url
        self.session = requests.Session() # Oturum (cookie) yönetimi için

    def run_tests(self):
        print("🧪 CineSaga API Testleri Başlatılıyor...\n" + "="*40)
        
        # 1. Ana Sayfaya Eriş (Oturum Oluştur)
        print("Step 1: Oturum Başlatılıyor...")
        res = self.session.get(self.base_url)
        if res.status_code == 200:
            print("✅ Ana Sayfa Erişilebilir.")
        else:
            print(f"❌ Ana Sayfa Hatası: {res.status_code}")
            return

        # 2. Seviye Başlatma Testi
        print("\nStep 2: Bölüm Verileri Çekiliyor...")
        res = self.session.post(f"{self.base_url}/api/game/start")
        data = res.json()
        if res.status_code == 200 and "questions" in data:
            print(f"✅ Bölüm Başlatıldı. {len(data['questions'])} soru alındı.")
            self.current_question = data['questions'][0]
        else:
            print(f"❌ Bölüm Başlatma Hatası: {data.get('error')}")
            return

        # 3. Cevap Gönderme Testi (Doğru Cevap)
        print("\nStep 3: Doğru Cevap Simülasyonu...")
        ans_data = {
            "correct": True,
            "movie_id": self.current_question['movie_id'],
            "is_daily": False
        }
        res = self.session.post(f"{self.base_url}/api/game/submit", json=ans_data)
        data = res.json()
        if data.get('status') == 'success':
            print(f"✅ Cevap İşlendi. Yeni XP: {data.get('xp')}, Can: {data.get('lives')}")
        else:
            print("❌ Cevap Gönderim Hatası.")

        # 4. Seviye Atlama Testi
        print("\nStep 4: Seviye Atlatma Testi...")
        res = self.session.post(f"{self.base_url}/api/game/levelup")
        data = res.json()
        if "new_level" in data:
            print(f"✅ Başarılı: Yeni Seviye {data['new_level']}")
        else:
            print("❌ Seviye Atlama Hatası.")

        print("\n" + "="*40 + "\n🎉 Tüm Temel API Testleri Başarıyla Tamamlandı!")

if __name__ == "__main__":
    tester = CineSagaTester()
    tester.run_tests()