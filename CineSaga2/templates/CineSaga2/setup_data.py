import requests
import json
import time
import sys
from config import Config

class DataSetupManager:
    """
    TMDB Veri Madencisi: Oyuna hayat verecek 2000 filmi 
    detaylı cast ve credit verileriyle birlikte yerel arşive çeker.
    """
    def __init__(self):
        self.api_key = Config.TMDB_API_KEY
        self.base_url = "https://api.themoviedb.org/3"
        self.target_file = Config.MOVIE_CACHE_FILE
        self.movies = []

    def fetch_all(self, total_pages=100):
        """100 sayfa (2000 film) veri çeker."""
        print(f"🚀 CineSaga Veri Operasyonu Başladı: {total_pages} sayfa taranacak...")
        
        for page in range(1, total_pages + 1):
            try:
                # 1. Popüler filmleri listele
                url = f"{self.base_url}/discover/movie"
                params = {
                    "api_key": self.api_key,
                    "language": "tr-TR",
                    "sort_by": "popularity.desc",
                    "page": page,
                    "vote_count.gte": 150 # Sadece belirli bir kitlesi olan filmler
                }
                
                response = requests.get(url, params=params)
                if response.status_code != 200:
                    print(f"❌ Sayfa {page} hatası: {response.status_code}")
                    continue

                data = response.json()
                results = data.get('results', [])

                for m in results:
                    # 2. Film detaylarını ve Credits (Cast) verisini çek
                    movie_details = self.get_movie_credits(m['id'])
                    if movie_details:
                        # Ana veriye cast'i enjekte et
                        m['cast'] = movie_details.get('cast', [])[:5] # İlk 5 başrol yeterli
                        m['tagline'] = movie_details.get('tagline', "")
                        self.movies.append(m)

                # Progress Bar (Basit)
                sys.stdout.write(f"\r✅ İlerleme: %{page} tamamlandı. ({len(self.movies)} film toplandı)")
                sys.stdout.flush()
                
                # TMDB Rate limit'e takılmamak için kısa mola
                time.sleep(0.1)

            except Exception as e:
                print(f"\n⚠️ Sayfa {page} sırasında hata: {str(e)}")

        self.save_to_json()

    def get_movie_credits(self, movie_id):
        """Filmin oyuncu kadrosunu çekmek için ayrı bir istek atar."""
        url = f"{self.base_url}/movie/{movie_id}"
        params = {
            "api_key": self.api_key,
            "append_to_response": "credits",
            "language": "tr-TR"
        }
        try:
            res = requests.get(url, params=params)
            if res.status_code == 200:
                data = res.json()
                return {
                    "cast": data.get('credits', {}).get('cast', []),
                    "tagline": data.get('tagline', "")
                }
        except:
            return None

    def save_to_json(self):
        """Toplanan verileri JSON formatında kaydeder."""
        print(f"\n💾 Veriler {self.target_file} dosyasına yazılıyor...")
        try:
            with open(self.target_file, 'w', encoding='utf-8') as f:
                json.dump(self.movies, f, ensure_ascii=False, indent=4)
            print("✨ Operasyon Başarılı! Oyun artık gerçek verilerle beslenebilir.")
        except Exception as e:
            print(f"❌ Kayıt Hatası: {str(e)}")

if __name__ == "__main__":
    setup = DataSetupManager()
    setup.fetch_all()