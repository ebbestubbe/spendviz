import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import spendviz.data as data

pd.set_option('display.expand_frame_repr', False)
def plot_data(df):
    # fig, ax = plt.subplots(nrows=2)
    # ax[0].plot(df['date'], df['amount'])
    # ax[1].plot(df['date'], df['balance'])
    mosaic = """
    A
    B
    C
    """

    fig = plt.figure(layout="constrained", figsize=(15, 10))
    ax_dict = fig.subplot_mosaic(mosaic)
    ax_dict["A"].plot(df["date"], df["amount"])
    ax_dict["B"].plot(df["date"], df["balance"])
    ax_dict["C"].hist(df["amount"], bins=100)
    return fig, ax_dict


def statsmeup(df):
    print(df.describe())


def get_extra_columns(df):
    expected_columns = set(
        [
            "date",
            "text",
            "amount",
            "balance",
            "currency",
            "Afstemning"
        ]
    )
    extra_columns = list(set(df.columns) - expected_columns)
    return extra_columns

def missing_data(df_in):
    df = df_in.copy()
    extra_columns = get_extra_columns(df)

    df['n_missing'] = df[extra_columns].isna().sum(axis=1)
    df['missing_vals'] = df[extra_columns].apply(find_missing_vals, axis=1)
    df = df.sort_values(["n_missing","text", "date"], ascending=[False, True, True])
    return df

# Function to find missing columns for each row
def find_missing_vals(row):
    missing_columns = row.index[row.isna()].tolist()
    return missing_columns



def main():
    filename = "eksport_large"
    # process_data(filename=filename)

    df = data.read_clean(filename)
    #statsmeup(df)
    df2 = data.attach_categories(df)
    print(df2)
    print(df2[df2["location"].isna() | df2["store"].isna()])
    df_missing = missing_data(df2)
    print("total missing: ", df_missing["n_missing"].sum())
    missing_category = df2[df2["category"].isna()].sort_values(["text", "date"], ascending=[True, True])
    print(missing_category)
    
    fig,ax = plt.subplots()
    weekly = df2.groupby(["store", pd.Grouper(key="date", freq="W")]).sum().reset_index()

    sns.lineplot(ax=ax, data=weekly, x='date', y="amount", hue='store')
    plt.show()
    print("foo")
    #plot_data(df)
    #plt.show()

def main2():
    filename = "eksport_large"
    # process_data(filename=filename)

    df = data.read_clean(filename)
    df['month'] = df['date'].dt.month
    df['year'] = df['date'].dt.year
    first_of_month = df.groupby(['year', 'month']).last()
    print("foo")
if __name__ == "__main__":

    main2()
 