"""English exemption: explicit queries, shipping, printing and document review."""
from .strings import tr, listed
import re

from .profile import PROTAGONIST

# What a player may call the certificate that is still at home.
CERTIFICATE = re.compile(r"成績|英檢|雅思|證書|ielts|certificate|score|transcript", re.IGNORECASE)


class EnglishMission:
    def __init__(self, on_message=lambda: None):
        self.on_message = on_message
        self.known = set()
        self.family = "new"
        self.dispatch_at = None
        self.arrival_at = None
        self.form_filed = False
        self.printer_loaded = False
        self.printed = False
        self.checked = set()
        self.accepted = False
        self.greeted = False
        self.messages = [("家人", tr('english.self_messages_01'))]

    def say(self, speaker, message):
        self.messages.append((speaker, message))
        if speaker != "我":
            self.on_message()

    def apply_llm_action(self, progress, action):
        """Apply a validated task state transition inferred from free-text family chat."""
        if action == "greet":
            self.greeted = True
            return None
        # The AI has just told the player that the certificate is on its way, but now and then it names the
        # action for the other stage. That must not leave the player waiting for a parcel nobody sends.
        if action == "request_original_and_address" and self.family == "address":
            action = "send_address"
        elif action == "send_address" and self.family == "new" and self._asked_for_certificate():
            action = "request_original_and_address"
        if action == "request_original" and self.family == "new":
            self.family = "address"
            return tr('english.apply_llm_action_01')
        if action == "send_address" and self.family == "address":
            self._start_packing(progress)
            progress.notify(tr('english.apply_llm_action_02'), tr('english.apply_llm_action_03'))
            return tr('english.apply_llm_action_04')
        if action == "request_original_and_address" and self.family == "new":
            self._start_packing(progress)
            progress.notify(tr('english.apply_llm_action_02'), tr('english.apply_llm_action_05'))
            return tr('english.apply_llm_action_04')
        return None

    def _asked_for_certificate(self):
        return any(speaker == "我" and CERTIFICATE.search(text) for speaker, text in self.messages)

    def greet_family(self):
        if self.greeted:
            return tr('english.greet_family_01')
        self.greeted = True
        self.say("我", tr('english.greet_family_02'))
        self.say("家人", tr('english.greet_family_03'))
        return tr('english.greet_family_04')

    def request_photo(self):
        self.say("我", tr('english.request_photo_01'))
        self.say("家人", tr('english.request_photo_02'))
        return tr('english.request_photo_03')

    def request_original(self):
        if self.family != "new":
            return tr('english.request_original_01')
        self.family = "address"
        self.say("我", tr('english.request_original_02'))
        self.say("家人", tr('english.request_original_03'))
        return tr('english.request_original_04')

    def send_address(self, progress, complete=True):
        if self.family != "address":
            return tr('english.send_address_01')
        if not complete:
            self.say("我", tr('english.send_address_02'))
            self.say("家人", tr('english.send_address_03'))
            return tr('english.send_address_04')
        self.say("我", tr('english.send_address_05', name=(PROTAGONIST.name), student_id=(PROTAGONIST.student_id), department_grade=(PROTAGONIST.department_grade), shipping_address=(PROTAGONIST.shipping_address)))
        self.say("家人", tr('english.send_address_06'))
        self._start_packing(progress)
        return tr('english.send_address_07')

    def _start_packing(self, progress):
        """Family packs for 20 game minutes; the parcel arrives 80 minutes after the address."""
        self.family = "packing"
        self.dispatch_at = progress.minutes + 20
        self.arrival_at = progress.minutes + 80

    def tick(self, progress):
        if self.family == "packing" and progress.minutes >= self.dispatch_at:
            self.family = "shipped"
            self.say("家人", tr('english.tick_01'))
            progress.notify(tr('english.tick_02'), tr('english.tick_03'))
        if self.family == "shipped" and progress.minutes >= self.arrival_at:
            self.family = "arrived"
            progress.notify(tr('english.tick_04'), tr('english.tick_05'), incoming=True)

    def read(self, topic):
        self.known.add(topic)

    def problems(self, exam, score, confirmed):
        """What does not match the certificate, by question of the form."""
        if exam != "ielts":
            return {"exam": tr('english.wrong_exam')}
        checks = (("score", score == "6.5", tr('english.wrong_score')),
                  ("same", confirmed, tr('english.not_confirmed')))
        return {question: text for question, right, text in checks if not right}

    def file_form(self):
        self.form_filed = True

    def steps(self):
        """The way from the online form to the office as (text, "done", "now" or "later")."""
        stages = ((tr('english.step_form'), self.form_filed), (tr('english.step_parcel'), self.family == "collected"),
                  (tr('english.step_print'), self.printed), (tr('english.step_office'), self.accepted))
        current = next((i for i, (_, done) in enumerate(stages) if not done), None)
        return tuple((text, "done" if done else "now" if i == current else "later")
                     for i, (text, done) in enumerate(stages))

    def collect(self, progress):
        if self.family == "collected":
            return tr('english.collect_01')
        if self.family != "arrived":
            return tr('english.collect_02')
        if not progress.require_student_card(tr('english.collect_03')):
            return tr('english.collect_04')
        self.family = "collected"
        progress.inventory.add("ielts_original")
        progress.notify(tr('english.collect_05'), tr('english.collect_06'))
        return tr('english.collect_07')

    def load_printer(self, progress):
        if self.printed:
            return tr('english.load_printer_01')
        if not self.form_filed:
            return tr('english.load_printer_02')
        if "ielts_original" not in progress.inventory:
            return tr('english.load_printer_03')
        self.printer_loaded = True
        return tr('english.load_printer_04')

    def print_documents(self, progress):
        if self.printed:
            return tr('english.print_documents_01')
        if not self.printer_loaded or not self.form_filed or "ielts_original" not in progress.inventory:
            return tr('english.print_documents_02')
        if "transit_card" not in progress.inventory or progress.transit < 2:
            return tr('english.print_documents_03')
        progress.transit -= 2
        progress.inventory.add("ielts_copy")
        progress.inventory.add("english_form")
        self.printed = True
        progress.notify(tr('english.print_documents_04'), tr('english.print_documents_05'))
        return tr('english.print_documents_06')

    def submit(self, progress, item):
        if self.accepted:
            return tr('english.submit_01')
        if not progress.require_student_card(tr('english.submit_02')):
            return tr('english.submit_03')
        required = ("student_card", "ielts_original", "ielts_copy", "english_form")
        missing = [progress.item_label(name) for name in required if name not in progress.inventory]
        if missing:
            return (tr('english.submit_04')+listed(missing)+
                    tr('english.submit_05'))
        if item not in required:
            return tr('english.submit_06')
        if item not in progress.inventory:
            return tr('english.submit_07')
        # Every document is already in hand (checked above), so one showing
        # hands the whole set over instead of four separate presses.
        self.checked.update(required)
        progress.inventory.remove("ielts_copy")
        progress.inventory.remove("english_form")
        progress.inventory.add("english_receipt")
        self.accepted = True
        progress.notify(tr('english.submit_08'), tr('english.submit_09'))
        return (tr('english.submit_10'))

    @property
    def waiting(self):
        return self.family in {"packing", "shipped"} and not self.accepted

    def objective(self):
        if self.accepted:
            return tr('english.objective_01')
        if self.family == "new":
            return tr('english.objective_02')
        if self.family == "address":
            return tr('english.objective_03')
        if self.family in {"packing", "shipped"}:
            if not self.form_filed:
                return tr('english.objective_04')
            return tr('english.objective_05')
        if self.family == "arrived":
            return tr('english.objective_06')
        if not self.form_filed:
            return tr('english.objective_07')
        if not self.printed:
            return tr('english.objective_08')
        return tr('english.objective_09')
