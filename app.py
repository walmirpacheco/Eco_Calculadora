from flask import Flask, render_template, request, jsonify
import math

app = Flask(__name__)

class CalculadoraSustentavel:
    def __init__(self):
        # Dados de transporte (valores de Curitiba - 2025)
        self.transporte = {
            'carro': {
                'custo_km': 0.66,  # R$/km (gasolina R$ 6,60/L + custos ocultos)
                'co2_km': 0.12     # kg CO₂/km
            },
            'onibus': {
                'custo_km': 0.60,  # R$ 6,00 por trajeto (média 10km)
                'co2_km': 0.03     # kg CO₂/km
            },
            'bicicleta': {
                'custo_km': 0.00,
                'co2_km': 0.00
            },
            'caminhada': {
                'custo_km': 0.00,
                'co2_km': 0.00
            }
        }
        
        # Dados de energia (Curitiba - 2025)
        self.energia = {
            'incandescente': {
                'watts': 60,
                'vida_util': 1000  # horas
            },
            'led': {
                'watts': 9,
                'vida_util': 25000  # horas
            },
            'tarifa': 0.75,  # R$/kWh
            'co2_kwh': 0.08  # kg CO₂/kWh
        }
    
    def calcular_transporte(self, km_dia, dias_semana, transporte_atual, transporte_novo):
        km_mes = km_dia * dias_semana * 4.3  # semanas no mês
        
        custo_atual = km_mes * self.transporte[transporte_atual]['custo_km']
        custo_novo = km_mes * self.transporte[transporte_novo]['custo_km']
        
        co2_atual = km_mes * self.transporte[transporte_atual]['co2_km']
        co2_novo = km_mes * self.transporte[transporte_novo]['co2_km']
        
        economia_mensal = custo_atual - custo_novo
        co2_reduzido = co2_atual - co2_novo
        
        return {
            'economia_mensal': round(economia_mensal, 2),
            'economia_anual': round(economia_mensal * 12, 2),
            'co2_reduzido': round(co2_reduzido, 2),
            'custo_atual': round(custo_atual, 2),
            'custo_novo': round(custo_novo, 2)
        }
    
    def calcular_energia(self, horas_dia, qtd_lampadas, tipo_atual, tipo_novo):
        # Consumo mensal em kWh
        consumo_atual = (self.energia[tipo_atual]['watts'] * horas_dia * qtd_lampadas * 30) / 1000
        consumo_novo = (self.energia[tipo_novo]['watts'] * horas_dia * qtd_lampadas * 30) / 1000
        
        # Custo mensal
        custo_atual = consumo_atual * self.energia['tarifa']
        custo_novo = consumo_novo * self.energia['tarifa']
        
        # Emissões
        co2_atual = consumo_atual * self.energia['co2_kwh']
        co2_novo = consumo_novo * self.energia['co2_kwh']
        
        economia_mensal = custo_atual - custo_novo
        co2_reduzido = co2_atual - co2_novo
        
        return {
            'economia_mensal': round(economia_mensal, 2),
            'economia_anual': round(economia_mensal * 12, 2),
            'co2_reduzido': round(co2_reduzido, 2),
            'consumo_atual': round(consumo_atual, 2),
            'consumo_novo': round(consumo_novo, 2)
        }

calc = CalculadoraSustentavel()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/calcular', methods=['POST'])
def calcular():
    try:
        dados = request.json
        
        # Cálculos de transporte
        transporte = calc.calcular_transporte(
            float(dados['km_dia']),
            float(dados['dias_semana']),
            dados['transporte_atual'],
            dados['transporte_novo']
        )
        
        # Cálculos de energia
        energia = calc.calcular_energia(
            float(dados['horas_dia']),
            float(dados['qtd_lampadas']),
            'incandescente',
            'led'
        )
        
        # Resultados consolidados
        resultado = {
            'transporte': transporte,
            'energia': energia,
            'total_mensal': transporte['economia_mensal'] + energia['economia_mensal'],
            'total_anual': transporte['economia_anual'] + energia['economia_anual'],
            'total_co2': transporte['co2_reduzido'] + energia['co2_reduzido']
        }
        
        return jsonify(resultado)
    
    except Exception as e:
        return jsonify({'erro': str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)