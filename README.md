# Coffee Archive by Javadli

ZIP-i çıxar və coffee-archive qovluğundakı index.html faylını brauzerdə aç. Server, quraşdırma və yığma əmri lazım deyil. Şriftlər lokaldır. Brauzer yaddaşa icazə verirsə, AZ / EN seçimi saxlanır.

## Yeni paylaşım əlavə etmək

Sayt Instagram-dan özü məlumat çəkmir. Yeni paylaşım üçün:

1. Paketin fotosunu assets qovluğuna qoy.
2. script.js faylının əvvəlində posts siyahısının ən yuxarısına yeni blok əlavə et (Baristica blokunu köçürüb dəyişmək ən asanıdır): roaster, coffee, process, score, photo, size (fotonun eni və hündürlüyü), url, sonra az və en mətnləri.

Bütün paylaşımlar sırası ilə “Paylaşdıqlarım” bölməsində durur. “Arxivdən” bölməsində featured: true yazılan rəy böyük görünür, heç birində yoxdursa, ən yeni rəy görünür. Lövhədə postun ilk slaydı görünür: onu assets qovluğuna qoyub cover sətrinə yaz. url paylaşımın Instagram linkidir, boş qalanda keçid profilə aparır. Narıncı “Növbəti rəy hazırlanır.” lövhəsini gizlətmək üçün showNext dəyərini false et.

## Digər dəyişikliklər

- Girişdəki üç foto: assets qovluğunda federal.webp (sol), hero.webp (orta) və united.webp (sağ). Eyni adla əvəz et, sonra script.js daxilində content.az və content.en bölmələrində təsvirləri (federal, hero, united) və foto altı yazıları (capLeft, capCentre, capRight) yenilə.
- Digər mətnlər content obyektindədir. Dizayn rəngləri styles.css daxilində :root hissəsindədir.
- Yuxarıdakı “coffee archive” yazısı orijinal loqodan kəsilib (assets/wordmark.png). Loqonun SVG faylı gələndə hər ikisi əvəz olunmalıdır.

## Netlify ilə pulsuz yayım

1. Yalnız saytı hamıya açmağa hazır olanda https://app.netlify.com/drop ünvanına daxil ol və hesabına keç. Pulsuz planı seç.
2. İçində index.html, styles.css, script.js və assets olan coffee-archive qovluğunu yüklə. README.md faylını yayım qovluğundan kənarda saxlaya bilərsən.
3. Verilən ünvanı aç və telefonda hər iki dili yoxla. Sosial şəbəkələr üçün index.html daxilində og:image dəyərini həmin saytın tam HTTPS ünvanı və /assets/og-image.jpg yolu ilə əvəz et. og:url üçün də saytın tam ünvanını əlavə et. Eyni layihənin Deploys bölməsinə yenilənmiş qovluğu yüklə.

GitHub Pages və Cloudflare Pages üçün də index.html kökdə qalmalıdır. Yığma əmri yoxdur.
