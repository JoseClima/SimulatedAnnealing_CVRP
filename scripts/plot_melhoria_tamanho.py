import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import glob

def plotar_comparacao():
    # Lê todos os CSVs da pasta
    arquivos = glob.glob("results/csv/*_summary.csv")
    if not arquivos:
        print("[!] Nenhum arquivo CSV encontrado em results/csv/")
        return

    dfs = [pd.read_csv(f) for f in arquivos]
    df = pd.concat(dfs, ignore_index=True)

    # Vamos focar apenas no teste de Temperatura Inicial (opcional, mas recomendado)
    # Se quiser todas as instâncias de todos os testes, apague a linha abaixo:
    df = df[df['experiment'].str.startswith('A_T', na=False)] 

    # 1. Criar as faixas de tamanho de instância (Bins)
    # Ex: de 30 a 45 clientes, 46 a 60, etc.
    bins = [0, 45, 60, 75, 100, 1000]
    labels = ['30-45', '46-60', '61-75', '76-100', '>100']
    
    df['tamanho_instancia'] = pd.cut(df['num_clients'], bins=bins, labels=labels)

    # 2. Agrupar e calcular as médias
    # Agrupamos pela faixa de tamanho e tiramos a média do custo inicial e do custo do SA
    resumo = df.groupby('tamanho_instancia', observed=False).agg(
        custo_inicial=('initial_solution_cost', 'mean'),
        custo_sa=('mean_cost', 'mean')
    ).reset_index()

    # Remove categorias vazias (se alguma faixa não tiver instâncias)
    resumo = resumo.dropna()

    # 3. Configurar o gráfico
    x = np.arange(len(resumo['tamanho_instancia']))
    width = 0.35  # Largura das barras

    fig, ax = plt.subplots(figsize=(10, 6))

    # Plota as duas barras lado a lado
    bars1 = ax.bar(x - width/2, resumo['custo_inicial'], width, label='Solução Inicial (Gulosa)', color='#d9534f', edgecolor='black')
    bars2 = ax.bar(x + width/2, resumo['custo_sa'], width, label='Solução SA (Média)', color='#5cb85c', edgecolor='black')

    # 4. Adicionar os valores no topo das barras e a porcentagem de melhoria
    for i in range(len(resumo)):
        # Valor Inicial
        ax.text(x[i] - width/2, bars1[i].get_height() + (bars1[i].get_height() * 0.02), 
                f'{bars1[i].get_height():.0f}', ha='center', va='bottom', fontsize=9)
        
        # Valor SA
        ax.text(x[i] + width/2, bars2[i].get_height() + (bars2[i].get_height() * 0.02), 
                f'{bars2[i].get_height():.0f}', ha='center', va='bottom', fontsize=9)

        # Porcentagem de melhoria em cima das duas barras
        melhoria = 100 * (bars1[i].get_height() - bars2[i].get_height()) / bars1[i].get_height()
        ax.text(x[i], max(bars1[i].get_height(), bars2[i].get_height()) * 1.1, 
                f'↓ {melhoria:.1f}%', ha='center', va='bottom', fontsize=11, fontweight='bold', color='#28a745')

    # Configurações de eixos e título
    ax.set_ylabel('Custo Médio', fontsize=12)
    ax.set_xlabel('Número de Clientes (N)', fontsize=12)
    ax.set_title('Impacto do SA: Solução Inicial vs Solução Final por Tamanho de Instância', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(resumo['tamanho_instancia'])
    
    # Grid e Legenda
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    ax.legend(loc='upper left', fontsize=11)
    
    # Ajustar o teto do eixo Y para caber os textos
    ax.set_ylim(0, resumo['custo_inicial'].max() * 1.2)

    plt.tight_layout()
    plt.savefig("results/solucoes/grafico_inicial_vs_sa.pdf", bbox_inches="tight")
    print("[OK] Gráfico salvo em: results/solucoes/grafico_inicial_vs_sa.pdf")
    plt.show()

if __name__ == "__main__":
    plotar_comparacao()