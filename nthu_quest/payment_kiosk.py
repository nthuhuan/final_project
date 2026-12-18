"""Contact-qualified degree-student payment screens, based on the supplied video."""
from .profile import PROTAGONIST


class PaymentKiosk:
    def __init__(self, world):
        self.world = world

    def open(self, source):
        p = self.world.progress
        if not p.card.lost:
            self.world.present("行政大樓自動繳費機", "目前沒有學生證補發繳費項目。")
        elif p.card.paid:
            self.world.present("補卡繳費紀錄", f"申請人：{PROTAGONIST.summary_line}\n已繳 200 元，不需再次付款。繳費收據在道具欄，製卡完成後到駐警隊領卡。")
        elif not p.card.reported:
            self.world.present("學生證補發", "請先用手機完成線上掛失，確認原學生證停用，再來繳費。")
        else:
            self.show("category", source)

    def show(self, step, source, code=False, birthday=False):
        w, p = self.world, self.world.progress
        nearby = w.nearby()
        if nearby is None or nearby.id != source:
            w.present("自動繳費機", "已離開原機器，這次未完成繳費。")
            return
        def go(next_step, c=code, b=birthday):
            self.show(next_step, source, c, b)
        if step == "category":
            w.present("自動繳費機 · 選擇身分", f"申請人：{PROTAGONIST.summary_line}\n請選擇申請人類別。", p.arrange("kiosk:category", [
                ("學位生", lambda: go("identity")),
                ("其他身分", lambda: w.present("身分類別", f"請選擇{PROTAGONIST.name}的身分類別「學位生」。尚未收費。"))]))
        elif step == "identity":
            w.present(
                "自動繳費機 · 驗證身分",
                f"申請人：{PROTAGONIST.summary_line}\n驗證碼：身分證／居留證末 6 碼\n生日：民國 YYYMMDD\n\n"
                f"核對{PROTAGONIST.name}的個人學籍資料。\n"
                "證號：" + ("已正確填寫" if code else "待核對") + "　生日：" + ("已正確填寫" if birthday else "待核對"),
                [
                    ("填入主角正確的證號末 6 碼", lambda: go("identity", True, birthday)),
                    ("填入主角正確的民國生日", lambda: go("identity", code, True)),
                    ("輸入不符的資料", lambda: go("identity", False, False)),
                    ("確定驗證", lambda: go("service") if code and birthday else w.present("驗證未完成", "證號或生日不符，尚未收費。請重新操作。")),
                ],
            )
        elif step == "service":
            w.present("自動繳費機 · 選擇服務項目", f"申請人：{PROTAGONIST.name}（學號 {PROTAGONIST.student_id}）\n請選擇需要辦理的項目。", p.arrange("kiosk:service", [
                ("學生證遺失補發 · 200 元 · 1 個工作天", lambda: go("quantity")),
                ("其他證明文件", lambda: w.present("服務項目", "補辦學生證請選「學生證遺失補發」。尚未收費。"))]))
        elif step == "quantity":
            w.present("自動繳費機 · 輸入參數", "請輸入申請份數。", p.arrange("kiosk:quantity", [
                ("1 份", lambda: go("confirm")),
                ("2 份", lambda: w.present("份數不符", "本次只補發一張學生證，請選 1 份。尚未收費。"))]))
        elif step == "confirm":
            w.present(
                "自動繳費機 · 確認繳費",
                f"申請人：{PROTAGONIST.summary_line}\n身分：學位生，驗證完成\n項目：學生證遺失補發\n份數：1\n費用：200 元\n現金：{p.cash} 元\n\n確認後才會扣款並列印繳費收據。",
                [("確認以現金支付 200 元", lambda: go("pay"))],
            )
        elif step == "pay":
            w.present("自動繳費機 · 繳費結果", w.transact(lambda: p.card.pay(p)))
        else:
            raise ValueError(f"未知的繳費步驟：{step}")
