import pandas as pd
import yingte
import jiuzhoutong

# 读取下级价格表，然后是读取负责人那一列
df_chanpinminxi = pd.read_excel("./工具表.xlsx",sheet_name = "下级价格匹配")
df_fuzerenminxi = pd.read_excel("./工具表.xlsx",sheet_name = "负责人匹配", usecols = ["负责人"])

# 调用写好的九州通清洗和英特清洗的啊方法，并把返回值赋新的表对象
df_1 = yingte.run_yingte()
df_2 = jiuzhoutong.run_jiuzhoutong()

# 用concat来连接2个表
df_hebing = pd.concat([df_1,df_2])

# 把时间列写为时间格式并dt.date，意思是只显示日期
df_hebing["时间"] = pd.to_datetime(df_hebing["时间"]).dt.date

#  用writer方法达到不覆写，创建多小表格的目的
with pd.ExcelWriter("./end.xlsx") as writer:

    # 先输出明细表
    df_hebing.to_excel(writer , sheet_name="清洗后的数据明细", index=False)

    # 对负责人列做排重和去空值
    fuzeren_list = df_fuzerenminxi["负责人"].dropna().unique()

    # 开始循环输出负责人的表格
    for name in fuzeren_list:

        # 定义新表格对象来做草稿放内容
        df_danrenyeji = pd.DataFrame()
        df_danrenyeji[["药品", "规格"]] = df_chanpinminxi[["药品", "规格"]]

        # 在最前面列新增一列，并在0索引写上名字
        df_danrenyeji.insert(0,"负责人","")
        df_danrenyeji.loc [0,"负责人"] = str(name)

        # 取出该负责人的行
        df_geren = df_hebing[df_hebing["负责人"]==name]

        # 分组求和不同药品规格的总价格的和，groupby也自带创建字典的功能
        df_geren_map = df_geren.groupby(["药品","规格"])["总价格"].sum()

        # 用查找方法把和放进对应的药品规格里
        df_danrenyeji["总价格"] = df_danrenyeji.set_index(["药品","规格"]).index.map(df_geren_map).fillna(0)

        # 放合计栏
        df_heji = pd.DataFrame({
            "药品":[""],
            "规格":["合计"],
            "总价格":[df_danrenyeji["总价格"].sum()]
        })

        # 连接合计和原表
        df_danrenyeji = pd.concat([df_danrenyeji,df_heji],ignore_index=True)

        # 输出最终的表格
        df_danrenyeji.to_excel(writer , sheet_name=str(name) , index=False)