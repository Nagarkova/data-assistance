import seaborn as sns
import matplotlib.pyplot as plt

def create_barplot(df, x, y):
    fig, ax = plt.subplots()
    sns.barplot(data=df, x=x, y=y, ax=ax)
    fig.tight_layout()
    return fig