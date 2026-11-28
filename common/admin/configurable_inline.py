from django.contrib import admin


class ConfigurableStackedInline(admin.StackedInline):
    add_at_top = False

    def __init__(self, parent_model, admin_site):
        super().__init__(parent_model, admin_site)
        if self.add_at_top:
            self.classes = (
                (*self.classes, "add-at-top") if self.classes else ("add-at-top",)
            )
