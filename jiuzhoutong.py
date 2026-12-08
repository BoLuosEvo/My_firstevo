import pandas as pd

def run_jiuzhoutong():
    # 读取杭州九州通流向原始文件
    df_zhou = pd.read_excel("./杭州九州通.xlsx")

    # 分别取工具表的过滤表和负责人匹配表，还有下级价格匹配表
    df_guolv = pd.read_excel("./工具表.xlsx",sheet_name = "过滤")
    df_fuzeren = pd.read_excel("./工具表.xlsx",sheet_name = "负责人匹配")
    df_xiajijiage = pd.read_excel("./工具表.xlsx",sheet_name = "下级价格匹配")

    # 0.筛选出黑名单中的单位并用~反转取对立,重置索引
    df_zhou = df_zhou[~df_zhou["销往单位"].isin(df_guolv["销往单位黑名单"])].reset_index(drop=True)

    # 新建一个准备存贮新的内容
    df_newzhou = pd.DataFrame()

    # 1.先提取日期，日期是str格式，调用to_datetime方法，format指定格式规则，dt.date指定输出格式
    df_newzhou["时间"] = pd.to_datetime(df_zhou["日期"],format="%Y-%m-%d",errors="coerce").dt.date

    # 2345.将区域，销往单位、药品名称、规格放进新表
    df_newzhou[["区域","销往单位","药品","规格"]] = df_zhou[["区域","销往单位","药品名称","规格"]]

    # 6.数量，并转浮点
    df_newzhou["数量"] = df_zhou["数量"].astype(float)

    # 匹配下级价格
    # 多条件匹配的写法和单条件有区别
    xiajijiage_map = df_xiajijiage.drop_duplicates(subset=["药品","规格"]).set_index(["药品","规格"])["下级价格"]
    df_newzhou["下级价格"] = df_newzhou.set_index(["药品","规格"]).index.map(xiajijiage_map)

    # 算合计价格
    df_newzhou["总价格"] = df_newzhou["数量"] * df_newzhou["下级价格"]

    # 7.匹配负责人
    # 先生成字典,先把源变成索引，再赋结果上去
    fuzeren_map = df_fuzeren.set_index("地区",)["负责人"]
    df_newzhou["负责人"] = df_newzhou["区域"].map(fuzeren_map)

    # 检查有没有未匹配成功的，做结果表
    unfind = df_newzhou["负责人"].isna().sum()
    print(f"为地区匹配完成负责人已完成，失败行数：{unfind}")

    # 如果有就生成一份结果表，没有就跳过
    if unfind != 0:
        df_unfind = df_newzhou[df_newzhou["负责人"].isna()]
        df_unfind = df_unfind["区域"]
        df_unfind.drop_duplicates(ignore_index=True).to_excel("./unfind_负责人.xlsx")
        print("未匹配成功的区域已经在原路径下生成新表格：unfind_负责人")
    # 8.批号
    df_newzhou["批号"] = df_zhou["批号"]

    # 9.平台
    df_newzhou["平台"] = "杭州九州通"

    #返回做好的表格
    return df_newzhou