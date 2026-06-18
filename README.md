Markdown
# AI Air Writing with Object Layer Tracking 🚀

Bu proje; Python, OpenCV ve MediaPipe kullanılarak geliştirilmiş, havada el hareketleriyle çizim yapmayı ve yazmayı sağlayan gelişmiş bir bilgisayarlı görü (computer vision) uygulamasıdır. 

Standart çizim uygulamalarından farklı olarak bu projede **Nesne Tabanlı Katman Yönetimi (Object-Based Layering)** kullanılmıştır. Kullanıcı elini her kaldırıp yeniden çizime başladığında, sistem bunu bağımsız bir nesne (stroke) olarak kaydeder ve benzersiz bir ID atar. Bu sayede ekrandaki diğer çizimler bozulmadan, sadece seçilen harf veya şekil bağımsız olarak taşınabilir.

## 🌟 Öne Çıkan Özellikler

* **Gerçek Zamanlı El Takibi:** MediaPipe altyapısı sayesinde minimum gecikmeyle parmak ucu tespiti.
* **Akıllı Katman Segmentasyonu:** Çizilen her bağımsız parçayı bellekte ayrı bir nesne matrisi olarak tutma.
* **Gelişmiş Taşıma Modu (Smart Move):** Taşıma moduna geçildiğinde el koordinatına en yakın nesneyi (Hit-Test analizi ile) otomatik seçip diğer çizimleri sabitleyerek taşıyabilme.
* **Dinamik HUD Kullanıcı Arayüzü:** Anlık modu (Çizim, Silme, Taşıma, Bekle), fırça boyutunu, seçili renk indikatörünü, toplam nesne sayısını ve seçili nesne ID'sini (`#selected_id`) gösteren şeffaf üst/alt bar tasarımı.

## 🛠️ Proje Yapısı (Modüller)

```text
├── main.py                 # Kamera akışını yöneten, klavye girdilerini alan ve HUD'ı basan ana döngü.
├── drawing_engine.py       # Çizim mantığı, nesne oluşturma, çarpışma testi (hit-test) ve katman yönetimi.
├── hand_tracker.py         # MediaPipe entegrasyonu ve el işaret noktalarının (landmarks) analizi.
├── gesture_controller.py   # El hareketlerinden mod tahmini (Draw/Erase/Move/Idle) yapan durum makinesi.
├── ui_config.py            # Renk tanımlamaları, fırça boyut sınırları ve mod sabitleri.
└── requirements.txt        # Projenin çalışması için gerekli kütüphanelerin listesi.
🚀 Kurulum ve Çalıştırma
Gereksinimler
Sisteminizde Python 3.8 veya üzeri bir sürümün kurulu olduğundan emin olun.

Bu depoyu bilgisayarınıza klonlayın:

Bash
git clone [https://github.com/KULLANICI_ADIN/air-writing-layer-tracking.git](https://github.com/KULLANICI_ADIN/air-writing-layer-tracking.git)
cd air-writing-layer-tracking
Gerekli bağımlılıkları yükleyin:

Bash
pip install -r requirements.txt
Uygulamayı başlatın:

Bash
python main.py
🎮 Kontroller ve Kısayollar
El Hareketleri (Modlar)
Çizim Modu (Cizim): İşaret parmağınızı havaya kaldırıp diğer parmaklarınızı kapattığınızda çizim başlar.

Silme Modu (Silme): İşaret ve orta parmağınızı birlikte kullanarak çizdiğiniz yolları silebilirsiniz.

Taşıma Modu (Tasima): Elinizi açık konuma getirerek veya tanımlı kavrama hareketini yaparak elinize en yakın çizim parçasını yakalayıp ekranda hareket ettirebilirsiniz.

Bekleme Modu (Bekle): Elinizi sistemin tanımadığı nötr bir duruma getirdiğinizde çizim duraklatılır.

Klavye Kısayolları
C : Ekrandaki tüm çizimleri ve katmanları temizler.

1 - 6 : ui_config.py içinde tanımlanmış renkler arasında hızlıca geçiş yapar.

+ / - : Fırça boyutunu (piksel cinsinden) dinamik olarak artırır veya azaltır.

Q veya ESC : Uygulamadan güvenli bir şekilde çıkış yapar.
