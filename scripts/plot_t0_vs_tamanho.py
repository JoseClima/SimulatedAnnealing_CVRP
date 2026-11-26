import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import glob

def plotar_t0_por_tamanho():
    arquivos = glob.glob("results/csv/*_summary.csv")
    if not arquivos:
        print("[!] Nenhum arquivo CSV encontrado.")
        return

    dfs = [pd.read_csv(f) for f in arquivos]
    df = pd.concat(dfs, ignore_index=True)
    df = df[df['experiment'].str.startswith('A_T', na=False)] 

    bins = [0, 60, 100, 1000]
    labels = ['30-60 clientes', '61-100 clientes', '> 100 clientes']
    df['faixa_tamanho'] = pd.cut(df['num_clients'], bins=bins, labels=labels)

    resumo = df.groupby(['faixa_tamanho', 'initial_temp'], observed=False).agg(
        custo_inicial=('initial_solution_cost', 'mean'),
        custo_sa=('mean_cost', 'mean')
    ).reset_index().dropna()

    fig, axes = plt.subplots(1, 3, figsize=(15, 5.5), sharey=True)
    fig.suptitle('Impacto da Temperatura Inicial (T₀) e do Tamanho da Instância na Melhoria do SA', fontsize=14, fontweight='bold')

    for i, ax in enumerate(axes):
        faixa = labels[i]
        dados_faixa = resumo[resumo['faixa_tamanho'] == faixa]

        if dados_faixa.empty:
            ax.set_visible(False)
            continue

        x = np.arange(len(dados_faixa))
        width = 0.35

        t0s = dados_faixa['initial_temp'].astype(int).astype(str)
        
        bars1 = ax.bar(x - width/2, dados_faixa['custo_inicial'], width, label='Inicial', color='#d9534f', edgecolor='black')
        bars2 = ax.bar(x + width/2, dados_faixa['custo_sa'], width, label='SA', color='#5cb85c', edgecolor='black')

        ax.set_title(faixa, fontsize=11)
        ax.set_xticks(x)
        ax.set_xticklabels(t0s, rotation=45)
        ax.set_xlabel('Temperatura Inicial (T₀)', fontsize=10)
        
        if i == 0:
            ax.set_ylabel('Custo Médio', fontsize=11)
        
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        ax.set_ylim(0, dados_faixa['custo_inicial'].max() * 1.15)

    handles, labels_legenda = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels_legenda, loc='upper right', bbox_to_anchor=(0.99, 0.9), fontsize=11)

    plt.tight_layout(rect=[0, 0, 0.95, 1])
    plt.savefig("results/solucoes/grafico_t0_vs_tamanho_slide.pdf", bbox_inches="tight")
    print("[OK] Gráfico salvo em: results/solucoes/grafico_t0_vs_tamanho_slide.pdf")

if __name__ == "__main__":
    plotar_t0_por_tamanho()