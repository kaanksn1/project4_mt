#!/usr/bin/env bash
# Kişi 5 — resmî koşu dosyaları runs/ altına konduktan sonra değerlendirmeyi başlatır.
#
#   bash eval/run_all.sh hazirla    # doğrula → skor → hata adayları → insan formu → hakem işleri
#   bash eval/run_all.sh hakemler   # Claude (12 işçi) ve Gemini (30 işçi) arka planda, iki set
#   bash eval/run_all.sh gform      # formun Google Forms sürümü: Apps Script (google_form.gs)
#   bash eval/run_all.sh form-topla yanitlar.csv      # Google Forms yanıt CSV'si (ya da doldurulmuş form.xlsx)
#   bash eval/run_all.sh birlestir  # hakem sonuçlarını birleştir (insan formu varsa --human ile)
#   bash eval/run_all.sh sunum      # sunum/data.json + rapor tabloları + sunumu yeniden üret
#                                   # (NODE_PATH = pptxgenjs'in node_modules klasörü; seçimler: sunum/selections.json)
#
# Hız denemesi (11 Ara): Claude 12 işçi ≈ 90 çağrı/dk, Gemini 30 işçi ≈ 38 çağrı/dk, hata yok.
# Deneme için: LIMIT=2 bash eval/run_all.sh hakemler (yön başına ilk 2 madde).
# Kesilirse aynı komut kaldığı yerden devam eder (biten işler tekrar çağrılmaz).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python3}
R=eval/reports
SETS=(flores custom)
GEMINI_CMD="agy -p {prompt} --disable-slash-commands --model 'Gemini 4 Hydrogen (Medium)'"

hazirla() {
  mkdir -p "$R"
  echo "== 1/5 koşu doğrulaması"
  $PY eval/verify_runs.py --manifest eval/manifests/score.json --out "$R/runs_check.md" \
    || { echo "DURDUR: $R/runs_check.md içindeki sorunlar çözülmeden devam edilmez"; exit 1; }
  echo "== 2/5 otomatik skorlar"
  $PY eval/score.py --manifest eval/manifests/score.json --out "$R/scores"
  echo "== 3/5 hata analizi adayları"
  $PY eval/examples.py --manifest eval/manifests/score.json --out "$R/error_candidates"
  echo "== 4/5 kör insan formu (FLORES + hizalama sayfası)"
  if [ -e "$R/human/form/mapping.json" ]; then
    echo "   form zaten var, yeniden üretilmedi ($R/human/form)"
  else
    $PY eval/human_form.py make --plan eval/plan/flores_plan.json --manifest eval/manifests/flores.json \
      --alignment-sample eval/alignment/alignment_check_sample.csv --out "$R/human/form"
  fi
  echo "== 5/5 hakem işleri"
  mkdir -p "$R/judge"
  for s in "${SETS[@]}"; do
    if [ -s "$R/judge/jobs_${s}.jsonl" ]; then
      echo "   jobs_${s}.jsonl zaten var, yeniden üretilmedi (hakem sonuçları ona bağlı)"; continue
    fi
    $PY eval/llm_judge.py prepare --plan "eval/plan/${s}_plan.json" --manifest "eval/manifests/${s}.json" \
      --out "$R/judge/jobs_${s}.jsonl"
  done
  codex_paketi
  cat <<EOF

Hazır. Sıradaki adımlar:
  1) mapping.json'ı formu göndermeden COMMIT et:
       git add $R/human/form/mapping.json $R/human/form/form_meta.json && git commit -m "eval: insan formu eşlemesi"
  2) Değerlendiriciye YALNIZCA şunu gönder: $R/human/form/form.xlsx
  3) bash eval/run_all.sh hakemler
  4) Codex için arkadaşa yalnızca: $R/judge/codex_paketi.zip (içindeki BENIOKU.txt'yi izler)
EOF
}

codex_paketi() {
  # Arkadaşın makinesi için: depo erişimi gerekmez, yalnızca Python 3.9+ ve codex.
  local tmp; tmp=$(mktemp -d)
  mkdir -p "$tmp/codex_paketi/eval"
  cp eval/__init__.py eval/human_form.py eval/llm_judge.py "$tmp/codex_paketi/eval/"
  cp "$R/judge/jobs_flores.jsonl" "$R/judge/jobs_custom.jsonl" "$tmp/codex_paketi/"
  cat > "$tmp/codex_paketi/BENIOKU.txt" <<'TXT'
Codex hakem koşusu (Kişi 5 / Serhan için)

1) Bu klasörde bir terminal aç. Gerekenler: python3 (3.9+), codex (giriş yapılmış).
2) MODEL yerine Codex'te kullandığın modelin tam adını yaz; iki komutu sırayla çalıştır:

python3 eval/llm_judge.py run --jobs jobs_flores.jsonl --judge codex --cmd "codex exec --skip-git-repo-check -m MODEL {prompt}" --workers 4 --out codex_flores.jsonl
python3 eval/llm_judge.py run --jobs jobs_custom.jsonl --judge codex --cmd "codex exec --skip-git-repo-check -m MODEL {prompt}" --workers 4 --out codex_custom.jsonl

   Önce denemek istersen komutun sonuna --limit 2 ekle (6 çağrı), sonra --limit'i kaldırıp
   aynı komutu tekrar çalıştır: biten işler tekrar çağrılmaz, kaldığı yerden devam eder.
   Hız sınırına takılırsan --workers 2 yap. Kesilirse aynı komutu yeniden çalıştır.
3) Bitince şu 4 dosyayı Serhan'a gönder:
   codex_flores.jsonl  codex_flores.jsonl.runs.jsonl  codex_custom.jsonl  codex_custom.jsonl.runs.jsonl
Dosyaları açıp düzenleme; birleştirme adımı içeriği iş dosyasına göre doğrular.
TXT
  (cd "$tmp" && rm -f codex_paketi.zip && zip -qr codex_paketi.zip codex_paketi)
  mv "$tmp/codex_paketi.zip" "$R/judge/codex_paketi.zip"
  rm -rf "$tmp"
  echo "   Codex paketi: $R/judge/codex_paketi.zip"
}

hakemler() {
  mkdir -p "$R/judge/logs"
  for s in "${SETS[@]}"; do [ -s "$R/judge/jobs_${s}.jsonl" ] || { echo "önce: bash eval/run_all.sh hazirla"; exit 1; }; done
  nohup caffeinate -i bash -c "
    for s in ${SETS[*]}; do
      $PY eval/llm_judge.py run --jobs $R/judge/jobs_\$s.jsonl --judge claude --workers 12 ${LIMIT:+--limit $LIMIT} --out $R/judge/claude_\$s.jsonl
    done" > "$R/judge/logs/claude.log" 2>&1 &
  echo "Claude başladı (pid $!), log: $R/judge/logs/claude.log"
  nohup caffeinate -i bash -c "
    for s in ${SETS[*]}; do
      $PY eval/llm_judge.py run --jobs $R/judge/jobs_\$s.jsonl --judge gemini --cmd \"$GEMINI_CMD\" --workers 30 ${LIMIT:+--limit $LIMIT} --out $R/judge/gemini_\$s.jsonl
    done" > "$R/judge/logs/gemini.log" 2>&1 &
  echo "Gemini başladı (pid $!), log: $R/judge/logs/gemini.log"
  echo "Tahmini süre: Claude ≈ 30 dk, Gemini ≈ 65 dk. İzlemek için: tail -f $R/judge/logs/*.log"
}

birlestir() {
  for s in "${SETS[@]}"; do
    results=()
    for j in claude gemini codex; do
      [ -s "$R/judge/${j}_${s}.jsonl" ] && results+=("$R/judge/${j}_${s}.jsonl")
    done
    [ ${#results[@]} -gt 0 ] || { echo "$s: sonuç yok"; continue; }
    human=()
    if [ "$s" = flores ] && [ -s "$R/human/collected.jsonl" ]; then human=(--human "$R/human/collected.jsonl"); fi
    echo "== $s: ${results[*]} ${human[*]:-}"
    $PY eval/llm_judge.py aggregate --jobs "$R/judge/jobs_${s}.jsonl" --results "${results[@]}" ${human[@]+"${human[@]}"} \
      --out "$R/judge/agg_${s}"
  done
}

gform() {
  $PY eval/gform.py build --form "$R/human/form/form.xlsx" --mapping "$R/human/form/mapping.json" \
    --out "$R/human/form/google_form.gs"
  cat <<EOF
Google Forms'u kurmak için:
  1) script.google.com → Yeni proje → $R/human/form/google_form.gs içeriğinin tamamını yapıştır
  2) Üstte createForm seçili → Çalıştır → Google izinlerini onayla
  3) Yürütme günlüğündeki DOLDURMA bağlantısını değerlendiriciye gönder (düzenleme bağlantısını değil)
  4) Yanıt gelince: Formlar → Yanıtlar → ⋮ → Yanıtları indir (.csv) → bash eval/run_all.sh form-topla <csv>
EOF
}

form_topla() {
  f=${1:?Google Forms yanıt CSV dosyası ya da doldurulmuş form.xlsx yolu gerekli}
  case "$f" in
    *.csv|*.CSV)
      $PY eval/gform.py convert --responses "$f" --form "$R/human/form/form.xlsx" \
        --out "$R/human/form_doldurulmus.xlsx"
      f="$R/human/form_doldurulmus.xlsx" ;;
  esac
  $PY eval/human_form.py collect --mapping "$R/human/form/mapping.json" --form "$f" --out "$R/human/collected.jsonl"
  $PY eval/alignment/sample_alignment.py --collect "$f" --report "$R/human/alignment_result.md"
}

sunum_uret() {
  $PY sunum/build_data.py
  node sunum/build_deck.js
}

case "${1:-}" in
  hazirla) hazirla ;;
  hakemler) hakemler ;;
  gform) gform ;;
  form-topla) form_topla "${2:-}" ;;
  birlestir) birlestir ;;
  sunum) sunum_uret ;;
  *) sed -n 2,14p "$0"; exit 2 ;;
esac
