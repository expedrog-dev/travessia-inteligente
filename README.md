# Travessia Inteligente · Smart City com ESP32

Faixa de pedestre inteligente feita com **ESP32 e MicroPython** e simulada no **Wokwi**. Sensores percebem quem está atravessando e o carro que se aproxima; o sistema reage com luz, som e semáforo para evitar atropelamentos.

Projeto em grupo de **Fundamentos de Sistemas Ciberfísicos**, PUCPR (2026): Giovanna, José e Pedro Henrique Santos Garcia.

- 🌐 **[Página do projeto](https://expedrog-dev.github.io/travessia-inteligente/)**
- ▶ **[Simulação no Wokwi](https://wokwi.com/projects/478492701227808769)**
- 🎬 **[Vídeo de apresentação](https://youtu.be/Vy6yfWcgIdk)**
- 📄 [Slides (PDF)](docs/Travessia%20Inteligente%20-%20slides.pdf)

## Como funciona
A cada 0,2 s o ESP32:
1. **Lê** o LDR (luz ambiente), o potenciômetro (velocidade simulada, 0 a 80 km/h) e 4 sensores ultrassônicos HC-SR04 (duas calçadas, meio da faixa e veículo).
2. **Trata** as leituras: valida o eco, converte µs em metros e o ADC em km/h e m/s.
3. **Interpreta**: calcula a distância de frenagem (v²/2a) e verifica se é dia ou noite e se há pedestre.
4. **Decide**: LED branco ilumina a faixa, LEDs verde/amarelo/vermelho sinalizam, o buzzer avisa em 3 tons e o semáforo fecha quando há **pedestre no meio da faixa e carro perto demais para frear**. Cada situação crítica é contada uma vez.

## Componentes e pinos
| Componente | GPIO |
|---|---|
| Potenciômetro (velocidade) | 4 |
| LDR | 15 |
| HC-SR04 veículo (TRIG/ECHO) | 13 / 12 |
| HC-SR04 calçada A | 25 / 18 |
| HC-SR04 calçada B | 2 / 16 |
| HC-SR04 meio da faixa | 22 / 21 |
| LED branco · vermelho · verde · amarelo | 14 · 27 · 26 · 5 |
| Semáforo vermelho | 17 |
| Buzzer (PWM) | 33 |

## Arquivos
- `codigo/main.py`: programa em MicroPython.
- `codigo/diagram.json`: circuito do Wokwi. Para montar de novo, crie um projeto ESP32 MicroPython no Wokwi e cole os dois arquivos.
- `docs/`: slides da apresentação.

## Limitações
A velocidade do carro é simulada por potenciômetro, a falha no sensor do carro é lida como "sem veículo" e o efeito do LED branco no LDR é simulado à mão. Próximos passos: modo seguro em caso de falha, display LCD, histerese nos limites e envio do contador à prefeitura.
