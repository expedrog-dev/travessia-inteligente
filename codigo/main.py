from machine import Pin, ADC, time_pulse_us, PWM
from utime import sleep, sleep_us, ticks_us

# Entradas 
pot = ADC(Pin(4))            # Potenciômetro 
pot.atten(ADC.ATTN_11DB)      

ldr = ADC(Pin(15))            # Fotoresistor
ldr.atten(ADC.ATTN_11DB)     

trigCarro = Pin(13, Pin.OUT)    # Sensor ultrasônico carro
echoCarro = Pin(12, Pin.IN)        

trigPedestre = Pin(25, Pin.OUT) # Sensor ultrasônico pedestre 1
echoPedestre = Pin(18, Pin.IN)

trigPedestre2 = Pin(2, Pin.OUT) # Sensor ultrassônico pedestre 2 
echoPedestre2 = Pin(16, Pin.IN)

trigPedestreMeio = Pin(22, Pin.OUT) # Sensor ultrassônico pedestre no meio da faixa
echoPedestreMeio = Pin(21, Pin.IN)

# Saídas 
ledBranco = Pin(14, Pin.OUT)         
ledVermelho = Pin(27, Pin.OUT)
ledVerde = Pin(26, Pin.OUT)
ledAmarelo = Pin(5, Pin.OUT)

semaforoVermelho = Pin(17, Pin.OUT)

buzzer = PWM(Pin(33))
buzzer.freq(1000)  
buzzer.duty(0)

ac = 5.0

contSituacaoCritica = 0  
travaCritica = False

def lerDistanciaMetros(pinTrig, pinEcho):
    
    pinTrig.value(0)
    sleep_us(2)
    pinTrig.value(1)
    sleep_us(10)
    pinTrig.value(0)

    duracao = time_pulse_us(pinEcho, 1, 30000)

    if duracao < 0:
        return 999.0

    distanciaCm = (duracao * 0.0343) / 2
    return distanciaCm / 100.0


def acionarSaidas(branco, verde, vermelho, amarelo, som=0, freqSom=1000, tempoSom=0.0):
    
    ledBranco.value(branco)
    ledVerde.value(verde)
    ledVermelho.value(vermelho)
    ledAmarelo.value(amarelo)
    
    if som > 0:
        buzzer.freq(freqSom)
        buzzer.duty(512)  # 50% de ciclo ativo (gera som)
        if tempoSom > 0:
            sleep(tempoSom)
            buzzer.duty(0)
    else:
        buzzer.duty(0)

print("--- Sistema de Faixa de Travessia Inteligente Iniciado ---")

while True:
   
    ehNoite = ldr.read() > 2000
    
    vKmh = (pot.read() / 4095) * 80
    vMs = vKmh / 3.6

    distP1 = lerDistanciaMetros(trigPedestre, echoPedestre)
    distP2 = lerDistanciaMetros(trigPedestre2, echoPedestre2)
    distPMeio = lerDistanciaMetros(trigPedestreMeio, echoPedestreMeio)

    distVeiculo = lerDistanciaMetros(trigCarro, echoCarro)

    pedestrePresente = (distP1 <= 1.0) or (distP2 <= 1.0)
    pedestreNaFaixa = distPMeio <= 2.0  

        
    if vMs > 0:
        distFrenagem = (vMs ** 2) / (2 * ac)
    else:
        distFrenagem = 0.0

    semVeiculo = distVeiculo > 4.0
    veiculoParado = (vKmh < 5) or (distVeiculo > distFrenagem + 1.5)
    frenagemDentroLimite = (vKmh >= 5) and (distVeiculo > distFrenagem) and not veiculoParado
    frenagemForaLimite = (vKmh >= 5) and (distVeiculo <= distFrenagem) and not semVeiculo

    situacaoCritica = pedestreNaFaixa and frenagemForaLimite

    if situacaoCritica:
        semaforoVermelho.value(1)  
        if not travaCritica:
            contSituacaoCritica += 1
            travaCritica = True
    else:
        semaforoVermelho.value(0)
        travaCritica = False

    if not ehNoite:
        periodo = "DIA"
        if not pedestrePresente:
            acionarSaidas(branco=0, verde=0, vermelho=0, amarelo=0, som=0)
            status = "Sem Pedestre -> Sistema Desligado (0%)"

        else:

            if situacaoCritica:
                acionarSaidas(branco=0, verde=0, vermelho=1,  amarelo=0, som=1, freqSom=2500, tempoSom=0.25)
                sleep(0.1)
                ledVermelho.value(0) 
                sleep(0.1)
                status = f"SITUAÇÃO CRÍTICA: Alto Risco de Colisão ->  Sinal Fecha / Vermelho Piscando / Bipe Forte / n°{contSituacaoCritica}"

            elif semVeiculo:
                acionarSaidas(branco=0, verde=0, vermelho=0,  amarelo=0, som=1, freqSom=800, tempoSom=0.03)
                status = "Pedestre Presente (Sem Veículo) -> Bipe Fraco"
                sleep(0.6) 

            elif veiculoParado:
                acionarSaidas(branco=0, verde=1, vermelho=0,  amarelo=0, som=1, freqSom=800, tempoSom=0.03)
                status = "Veículo Lento/Distante -> Faixa 100% Verde / Bipe Fraco"
                sleep(0.6) 

            elif frenagemDentroLimite:
                acionarSaidas(branco=1, verde=0, vermelho=0,  amarelo=1, som=1, freqSom=1500, tempoSom=0.15)
                sleep(0.2)
                ledAmarelo.value(0) 
                ledBranco.value(0)
                sleep(0.2)
                status = "ATENÇÃO: Dentro do Limite -> Luz Branca/Amarela / Bipe Médio"

            elif frenagemForaLimite:
                acionarSaidas(branco=0, verde=0, vermelho=1,  amarelo=0, som=1, freqSom=2500, tempoSom=0.25)
                sleep(0.1)
                ledVermelho.value(0) 
                sleep(0.1)
                status = "EMERGÊNCIA: Risco de Colisão -> Vermelho Piscando / Bipe Forte"

    
    else:
        periodo = "NOITE"
        if not pedestrePresente:
            acionarSaidas(branco=1, verde=0, vermelho=0,  amarelo=0, som=0)
            status = "Sem Pedestre -> Iluminação Noturna de Apoio (20%)"

        else:

            if situacaoCritica:
                acionarSaidas(branco=0, verde=0, vermelho=1,  amarelo=0, som=1, freqSom=2500, tempoSom=0.25)
                sleep(0.1)
                ledVermelho.value(0) 
                sleep(0.1)
                status = f"SITUAÇÃO CRÍTICA: Alto Risco de Colisão ->  Sinal Fecha / Vermelho Piscando / Bipe Forte / n°{contSituacaoCritica}"

            elif semVeiculo or veiculoParado:
                acionarSaidas(branco=1, verde=0, vermelho=0,  amarelo=0, som=1, freqSom=800, tempoSom=0.03)
                sleep(0.3) 
                ledBranco.value(0)
                sleep(0.3)
                status = "Pedestre/Veículo Lento -> Faixa 100% Branca / Bipe Fraco"

            elif frenagemDentroLimite:
                acionarSaidas(branco=1, verde=0, vermelho=1,  amarelo=0, som=1, freqSom=1500, tempoSom=0.15)
                sleep(0.2)
                ledVermelho.value(0) 
                ledBranco.value(0)
                sleep(0.2)
                status = "ATENÇÃO: Dentro do Limite -> Luz Branca/Vermelha / Bipe Médio"

            elif frenagemForaLimite:
                acionarSaidas(branco=0, verde=0, vermelho=1,  amarelo=0, som=1, freqSom=2500, tempoSom=0.25)
                status = "EMERGÊNCIA: Risco de Colisão -> Vermelho Piscando / Bipe Forte"
                sleep(0.1)
                ledVermelho.value(0) 
                sleep(0.1)

    
    pedestreTexto = f"NO MEIO ({distPMeio:.1f}m)" if pedestreNaFaixa else (f"SIM (P1:{distP1:.1f}m | P2:{distP2:.1f}m)" if pedestrePresente else "NÃO")
    print(f"\n[{periodo}] Pedestre: {pedestreTexto} | Vel: {vKmh:.1f}km/h | Dist.Carro: {distVeiculo:.2f}m | Dist.Frenagem: {distFrenagem:.2f}m | Status: {status}")
    
    sleep(0.2)

    