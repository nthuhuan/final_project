"""HUD side of the optional OpenAI features: free-text chats and add-course emails."""
from .strings import tr
from .llm import build_progress_context, build_room_context
from .progress import CHAT_ROOM_TITLES


class HUDMessaging:
    """Mixed into HUD; uses its phone, composer, llm, progress and user_settings."""

    def _test_llm_connection(self, settings):
        self.phone.sync_email_mode()
        if not settings.llm_configured or self.llm.testing_connection:
            return
        settings.begin_llm_check()
        self.modern_phone.blur_chat_input()
        self.settings_modal.set_test_status(tr('hud_llm.test_llm_connection_01'))

        def done(value, error):
            # The player may have edited the key/model or removed it while
            # this request was in flight. Only validate its original configuration.
            if settings is not self.user_settings or settings.llm_status != "testing":
                if self.user_settings.llm_status == "untested":
                    self._test_llm_connection(self.user_settings)
                return
            settings.finish_llm_check(error)
            if error is not None:
                self.settings_modal.set_test_status(tr('hud_llm.done_01', llm_error=(settings.llm_error)), ok=False)
            else:
                self.settings_modal.set_test_status(value, ok=True)
            self.changed = True

        self.llm.test_connection(settings.openai_api_key, settings.openai_model, done)

    def open_chat_composer(self, room):
        if not self.user_settings.llm_enabled:
            return
        titles = CHAT_ROOM_TITLES
        room_title = titles.get(room, room)
        if self.phone.opened and self.phone.path[-1] == ("chat_room", room):
            self.modern_phone.focus_chat_input(room)
            self.changed = True
            return

        def submit(user_text):
            self._send_llm_chat(room, room_title, user_text)

        self.composer.open_chat(room_title, submit)
        self.changed = True

    def _send_llm_chat(self, room, room_title, user_text):
        if not self.user_settings.llm_enabled or room in self.llm.busy_rooms:
            return
        messages = self.progress.english.messages if room == "family" else self.progress.chats.messages[room]
        history_before = list(messages)
        messages.append(("我", user_text))
        self.phone.scroll = 100000
        self.modern_phone.scroll_chat_to_bottom()
        self.changed = True

        context = build_room_context(self.progress, room)

        def done(result, error):
            if error is not None:
                messages.append(("系統", tr('hud_llm.done_02', error=(error))))
            else:
                messages.append((result["speaker"], result["reply"]))
                self.progress.signal_phone_message()
                if room == "family" and result.get("action") and result["action"] != "none":
                    self.progress.english.apply_llm_action(self.progress, result["action"])
                viewing_room = self.phone.opened and self.phone.path[-1] == ("chat_room", room)
                if not viewing_room:
                    self.progress.notify(tr('hud_llm.done_03', value=(result['speaker'])), result["reply"])
            if self.phone.path[-1] == ("chat_room", room):
                self.phone.scroll = 100000
                self.modern_phone.scroll_chat_to_bottom()
            self.changed = True

        self.llm.send_chat(
            room,
            history_before,
            user_text,
            context,
            self.user_settings.openai_api_key,
            self.user_settings.openai_model,
            done,
        )

    def _email_history_pairs(self):
        en = self.progress.enrollment
        pairs = []
        reply_by_mail = {rep.mail_index: rep.body for rep in en.replies}
        for idx, sent in enumerate(en.sent):
            if idx in reply_by_mail:
                pairs.append((sent.draft.render(), reply_by_mail[idx]))
        return pairs

    def open_email_composer(self):
        if not self.user_settings.llm_enabled:
            return
        en = self.progress.enrollment

        def submit(subject, body):
            mail_index, msg = en.send_free_mail(self.progress, subject, body)
            self.phone.show_result(tr('phone.email_title'), msg)
            self.changed = True
            if mail_index is not None:
                context = build_progress_context(self.progress)
                provided_snapshot = tuple(en.provided_info)
                history_snapshot = self._email_history_pairs()

                def done(result, error):
                    if error is not None:
                        en.apply_llm_review(self.progress, mail_index, None, "", ())
                    else:
                        en.apply_llm_review(
                            self.progress,
                            mail_index,
                            result["approved"],
                            result["reply"],
                            result["missing"],
                            verdict=result.get("verdict", ""),
                            newly_provided=result.get("newly_provided", ()),
                        )
                    self.changed = True

                self.llm.review_email(
                    mail_index,
                    subject,
                    body,
                    context,
                    self.user_settings.openai_api_key,
                    self.user_settings.openai_model,
                    done,
                    already_provided=provided_snapshot,
                    history=history_snapshot,
                )

        self.composer.open_email(
            submit,
            provided_info=en.provided_info,
            missing_hint=en.missing_info(),
        )
        self.changed = True
