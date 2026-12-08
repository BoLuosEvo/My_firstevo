import pandas as pd

def run_yingte():
    # 读取宁波英特流向原始文件
    df_ying = pd.read_excel("./宁波英特.xlsx")

    # 分别取工具表的负责人匹配表，还有下级价格匹配表
    df_fuzeren = pd.read_excel("./工具表.xlsx",sheet_name = "负责人匹配")
    df_xiajijiage = pd.read_excel("./工具表.xlsx",sheet_name = "下级价格匹配")

    # 取出销售和销退的内容
    df_ying = df_ying[df_ying["单据类型"].isin(["销售","销退"])].reset_index(drop=True)

    # 新建一个准备存储新的内容
    df_newying = pd.DataFrame()

    # 1.先提取日期
    df_newying["时间"] = pd.to_datetime(df_ying["仓库账时间"].str[:10],format="%Y-%m-%d",errors="coerce").dt.date

    # 2.接着是区域，销往单位，药品名称，规格，数量
    df_newying[["区域","销往单位","药品","规格","数量"]] = df_ying[["地区","单位名称","货品名称","规格","数量"]]

    # 3.匹配下级价格,先用drop_duplicates删除重复值，再设置双列为索引，索引会自动带进下级价格列
    xiajijiage_map = df_xiajijiage.drop_duplicates(subset=["药品","规格"]).set_index(["药品","规格"])["下级价格"]
    df_newying["下级价格"] = df_newying.set_index(["药品","规格"]).index.map(xiajijiage_map)

    # 算合计价格
    df_newying["总价格"] = df_newying["数量"] * df_newying["下级价格"]

    # 匹配负责人
    fuzeren_map = df_fuzeren.set_index("地区")["负责人"]
    df_newying["负责人"] = df_newying["区域"].map(fuzeren_map)

    # 批号
    df_newying["批号"] = df_ying["批号"].astype(str)

    # 平台
    df_newying["平台"] = "宁波英特"

    #返回最后的表
    return df_newying