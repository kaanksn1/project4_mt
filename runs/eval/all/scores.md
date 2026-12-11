# Otomatik skorlar

Fark = pivot − direct. Eşli bootstrap: 1000 örnek, seed 20261212; p tek yönlü (gözlenen farkın tersine düşen örneklerin oranı).

## BLEU

| Veri seti | Yön | Tür | n | direct | pivot | Fark | Farkın %95 GA | p |
|---|---|---|---|---|---|---|---|---|
| flores | deu_Latn-tur_Latn | pretrained_inference | 1012 | 16.6 | 17.5 | +0.9 | [+0.3, +1.6] | 0.002 |
| flores | tur_Latn-deu_Latn | pretrained_inference | 1012 | 21.0 | 22.7 | +1.7 | [+0.9, +2.4] | 0.000 |
| custom | deu_Latn-tur_Latn | pretrained_inference | 264 | 15.1 | 16.1 | +1.0 | [-0.4, +2.6] | 0.077 |
| custom | tur_Latn-deu_Latn | pretrained_inference | 264 | 23.5 | 21.0 | -2.5 | [-4.2, -0.9] | 0.001 |

## chrF++

| Veri seti | Yön | Tür | n | direct | pivot | Fark | Farkın %95 GA | p |
|---|---|---|---|---|---|---|---|---|
| flores | deu_Latn-tur_Latn | pretrained_inference | 1012 | 46.3 | 47.0 | +0.7 | [+0.2, +1.2] | 0.003 |
| flores | tur_Latn-deu_Latn | pretrained_inference | 1012 | 48.0 | 50.0 | +2.0 | [+1.4, +2.5] | 0.000 |
| custom | deu_Latn-tur_Latn | pretrained_inference | 264 | 41.6 | 43.1 | +1.6 | [+0.3, +2.8] | 0.008 |
| custom | tur_Latn-deu_Latn | pretrained_inference | 264 | 49.5 | 48.2 | -1.3 | [-2.4, -0.2] | 0.013 |

## sacreBLEU imzaları

- `nrefs:1|case:mixed|eff:no|tok:13a|smooth:exp|version:2.6.0`
- `nrefs:1|case:mixed|eff:yes|nc:6|nw:2|space:no|version:2.6.0`
