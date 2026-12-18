# Ifa Binary Encoding Standard (v0.3)

Educational / research convention for mapping Odu marks to binary.

## Mark mapping

| Mark | Meaning | Bit |
|------|---------|-----|
| I (single / open) | light | 1 |
| II (double / closed) | dark | 0 |

## Structure

- Each **leg** is 4 marks → 4 bits (0–15)
- Full **Odu** is right leg then left leg → 8 bits (0–255)
- Integer form: `(right << 4) | left`
- **Meji** when both legs are identical

## Instruments

- **Opele**: eight pods in one throw; open=1, closed=0; right side then left side, top to bottom
- **Ikin**: sixteen nuts; remainder 1 → single; remainder 2 → double; other counts discarded; eight kept draws complete the figure

## Sky correspondence (study map only)

- Right leg from solar longitude in 16 × 22.5° sectors
- Left leg from (lunar elongation sector + name letter-sum mod 16)
- Not traditional divination

## Ethics

Structural encoding only. No full ese corpus. Authentic consultation belongs with trained practitioners.
