"""Full-text view inside the existing suona worker; no notifier process."""
from i18n import tr
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk,Pango

class NotificationView:
    def __init__(self,message,test_mode,action,auto_show=True):
        ready,_=Gtk.init_check()
        if not ready:raise RuntimeError(tr('sessione grafica non disponibile'))
        self.window=Gtk.Window(title='suona · TEST CODEX' if test_mode else tr('suona · Messaggio completo'))
        self.window.set_focus_on_map(False)
        display=Gdk.Display.get_default()
        monitor=display.get_primary_monitor() or display.get_monitor(0)
        area=monitor.get_workarea()
        width=min(760,int(area.width*.9))
        lines=sum(max(1,(len(line)+max(20,(width-40)//8)-1)//max(20,(width-40)//8)) for line in message.split('\n'))
        height=min(max(550,430+22*lines),int(area.height*.8))
        self.window.set_default_size(width,height)
        self.window.connect('delete-event',self.hide)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=14)
        box.set_border_width(20);self.window.add(box)
        heading=Gtk.Label(label=tr('TEST CODEX — COLLAUDO') if test_mode else tr('suona — Messaggio completo'))
        heading.set_xalign(0);box.pack_start(heading,False,False,0)
        scroller=Gtk.ScrolledWindow();scroller.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        self.message=Gtk.Label(label=message)
        self.message.set_selectable(True);self.message.set_line_wrap(True)
        self.message.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.message.set_ellipsize(Pango.EllipsizeMode.NONE)
        self.message.set_xalign(0);self.message.set_yalign(0)
        self.message.set_max_width_chars(85)
        scroller.add(self.message);box.pack_start(scroller,True,True,0)
        self.status=Gtk.Label();self.status.set_xalign(0);self.status.set_line_wrap(True)
        box.pack_start(self.status,False,False,0)
        history=Gtk.Expander(label=tr('Ultimi messaggi'))
        history.set_expanded(True)
        history_box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6)
        history.add(history_box)
        controls=Gtk.Box(spacing=10)
        controls.pack_start(Gtk.Label(label=tr('Messaggi da mostrare:')),False,False,0)
        self.history_count=Gtk.ComboBoxText()
        for count in [2,*range(10,101,10)]:self.history_count.append(str(count),str(count))
        self.history_count.set_active_id('2')
        controls.pack_start(self.history_count,False,False,0)
        history_box.pack_start(controls,False,False,0)
        history_scroll=Gtk.ScrolledWindow()
        history_scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        history_scroll.set_min_content_height(150)
        self.history_text=Gtk.TextView()
        self.history_text.set_editable(False);self.history_text.set_cursor_visible(False)
        self.history_text.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        history_scroll.add(self.history_text)
        history_box.pack_start(history_scroll,True,True,0)
        box.pack_start(history,False,False,0)
        self.history_count.connect('changed',self.refresh_history)
        history.connect('notify::expanded',lambda *_:self.refresh_history())
        self.refresh_history()
        buttons=Gtk.Box(spacing=12)
        for title,option in [(tr('Ferma notifica acustica'),'--stop'),(tr('Pausa 60 secondi'),'--snooze=60')]:
            button=Gtk.Button(label=title)
            button.connect('clicked',lambda button,option=option:action(option))
            buttons.pack_start(button,False,False,0)
        box.pack_start(buttons,False,False,0)
        if test_mode:
            self.window.get_style_context().add_class('suona-test')
            provider=Gtk.CssProvider()
            provider.load_from_data(b'.suona-test, .suona-test viewport, .suona-test scrolledwindow {background-color:#a71924;} .suona-test label {color:white;} .suona-test button label {color:#222;}')
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),provider,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        if auto_show:self.window.show_all()
    def hide(self,*args):
        self.window.hide();return True
    def refresh_history(self,*args):
        try:
            from message_history import latest,format_messages
            text=format_messages(latest(int(self.history_count.get_active_id() or '2')))
        except Exception as error:text=tr('Storico non disponibile: {_0}', _0=error)
        self.history_text.get_buffer().set_text(text)
    def show(self):
        self.refresh_history()
        self.window.show_all();self.window.present()
    def update(self,body):
        if self.status.get_text()!=body:self.status.set_text(body)
    def close(self):self.window.destroy()
