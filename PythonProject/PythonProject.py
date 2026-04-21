import reflex as rx
from datetime import datetime
from dataclasses import dataclass, field
import random

# --- DATA MODELS ---
# We use a standard Python dataclass for maximum stability across Reflex versions.
@dataclass
class TaskItem:
    id: str
    title: str
    description: str = "No description provided."
    category: str = "General"
    priority: str = "Medium"
    status: str = "Pending" 
    created_at: str = datetime.now().strftime("%b %d, %H:%M")

# --- STATE MANAGEMENT ---
class State(rx.State):
    """
    Advanced State Management.
    Includes explicit setters to avoid Reflex AttributeError bugs.
    """
    
    # Core Application Data
    tasks: list[TaskItem] = [
        TaskItem(id="7721", title="Database Migration", category="College", priority="High", status="In Progress"),
        TaskItem(id="8832", title="UI Animation Tuning", category="Design", priority="Medium", status="Pending"),
        TaskItem(id="9943", title="Final Documentation", category="College", priority="Low", status="Completed"),
    ]
    
    # Form Input States
    task_title: str = ""
    task_desc: str = ""
    task_cat: str = "General"
    task_prio: str = "Medium"
    
    # Filter & Search States
    search_value: str = ""
    filter_cat: str = "All"
    filter_status: str = "All"
    
    # UI Control States
    sidebar_visible: bool = True
    active_dashboard_tab: str = "Overview"

    # --- EXPLICIT SETTERS (Handles the 'set_attribute' bug) ---
    def update_title(self, val: str):
        self.task_title = val

    def update_desc(self, val: str):
        self.task_desc = val

    def update_search(self, val: str):
        self.search_value = val

    def update_category(self, val: str):
        self.task_cat = val

    def update_priority(self, val: str):
        self.task_prio = val

    def update_filter_status(self, val: str):
        self.filter_status = val

    def toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible

    # --- CORE BUSINESS LOGIC ---
    def create_new_task(self):
        if not self.task_title.strip():
            return rx.window_alert("Task title is required!")
            
        new_obj = TaskItem(
            id=str(random.randint(10000, 99999)),
            title=self.task_title,
            description=self.task_desc,
            category=self.task_cat,
            priority=self.task_prio
        )
        self.tasks.append(new_obj)
        self.task_title = ""
        self.task_desc = ""

    def remove_task(self, task_id: str):
        self.tasks = [t for t in self.tasks if t.id != task_id]

    def modify_status(self, task_id: str, new_val: str):
        for t in self.tasks:
            if t.id == task_id:
                t.status = new_val
        self.tasks = self.tasks # Manual trigger for state update

    # --- COMPUTED VARS (ALGORITHMS) ---
    @rx.var
    def filtered_data(self) -> list[TaskItem]:
        results = self.tasks
        if self.search_value:
            results = [t for t in results if self.search_value.lower() in t.title.lower()]
        if self.filter_cat != "All":
            results = [t for t in results if t.category == self.filter_cat]
        if self.filter_status != "All":
            results = [t for t in results if t.status == self.filter_status]
        return results

    @rx.var
    def get_total_tasks(self) -> int: 
        return len(self.tasks)

    @rx.var
    def get_completion_percent(self) -> int:
        if not self.tasks: return 0
        done = len([t for t in self.tasks if t.status == "Completed"])
        return int((done / len(self.tasks)) * 100)

# --- COMPONENT LIBRARY ---

def sidebar_nav_element(label: str, icon: str):
    return rx.hstack(
        rx.text(icon, font_size="1.2em"),
        rx.text(label, font_weight="500"),
        width="100%",
        padding="0.7em 1.2em",
        border_radius="12px",
        cursor="pointer",
        color="#CBD5E0",
        _hover={"bg": "#2D3748", "color": "white", "transform": "translateX(5px)"},
        transition="all 0.2s"
    )

def stats_widget(title: str, value: str, icon: str, color_hex: str):
    return rx.vstack(
        rx.hstack(
            rx.box(
                rx.text(icon, font_size="20px"),
                bg=f"{color_hex}22", # Light transparency
                padding="12px",
                border_radius="15px",
            ),
            rx.spacer(),
            rx.text(title, font_size="13px", color="#718096", font_weight="600"),
            width="100%",
            align_items="center",
        ),
        rx.heading(value, size="8", color="#1A202C", padding_top="0.2em"),
        width="100%",
        bg="white",
        padding="1.5em",
        border_radius="24px",
        box_shadow="0 4px 20px rgba(0,0,0,0.04)",
        border="1px solid #F7FAFC",
    )

def task_item_renderer(task: TaskItem):
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.heading(task.title, size="4", color="#2D3748"),
                rx.text(task.description, font_size="12px", color="#718096", line_limit=1),
                rx.hstack(
                    rx.badge(task.category, variant="soft", color_scheme="blue", radius="full"),
                    rx.badge(task.priority, variant="surface", color_scheme="orange", radius="full"),
                    rx.text(f"Ref: {task.id}", font_size="10px", color="#A0AEC0"),
                    spacing="3",
                    padding_top="0.5em",
                ),
                align_items="start",
            ),
            rx.spacer(),
            rx.vstack(
                rx.select(
                    ["Pending", "In Progress", "Completed"],
                    value=task.status,
                    on_change=lambda v: State.modify_status(task.id, v),
                    size="1",
                    variant="soft",
                ),
                rx.button(
                    "Remove", 
                    on_click=lambda: State.remove_task(task.id),
                    color_scheme="red", 
                    variant="ghost",
                    size="1",
                ),
                align_items="end",
            ),
            width="100%",
        ),
        padding="1.5em",
        bg="white",
        border_radius="20px",
        border="1px solid #EDF2F7",
        _hover={"border_color": "#4f46e5", "box_shadow": "lg"},
        transition="all 0.2s ease",
        margin_bottom="1em",
    )

# --- MAIN PAGE STRUCTURE ---

def index():
    return rx.box(
        rx.hstack(
            # --- SIDEBAR COMPONENT ---
            rx.cond(
                State.sidebar_visible,
                rx.vstack(
                    rx.hstack(
                        rx.box(width="12px", height="12px", bg="#4f46e5", border_radius="full"),
                        rx.heading("ZenTask", color="white", size="7"),
                        padding_y="2.5em",
                    ),
                    rx.text("MAIN MENU", font_size="10px", color="#4A5568", font_weight="bold", letter_spacing="1.5px"),
                    sidebar_nav_element("Dashboard", "🏠"),
                    sidebar_nav_element("Team Tasks", "👥"),
                    sidebar_nav_element("Analytics", "📈"),
                    sidebar_nav_element("Settings", "⚙️"),
                    rx.spacer(),
                    rx.vstack(
                        rx.text("Storage Used", font_size="11px", color="gray"),
                        rx.progress(value=45, width="100%", size="1", color_scheme="indigo"),
                        padding="1.5em",
                        bg="#1A202C",
                        width="100%",
                        border_radius="15px",
                    ),
                    width="280px",
                    height="100vh",
                    bg="#0F172A",
                    padding="2em",
                    align_items="start",
                    spacing="2",
                ),
            ),
            
            # --- MAIN CONTENT AREA ---
            rx.vstack(
                # Header Navigation Bar
                rx.hstack(
                    rx.button(
                        rx.icon(tag="menu"), 
                        on_click=State.toggle_sidebar, 
                        variant="ghost",
                        color="#4A5568"
                    ),
                    rx.heading("Productivity Overview", size="6", color="#1A202C"),
                    rx.spacer(),
                    rx.input(
                        placeholder="Global search...",
                        value=State.search_value,
                        on_change=State.update_search,
                        width="320px",
                        border_radius="full",
                        bg="#F7FAFC",
                        border="none",
                        _focus={"bg": "white", "box_shadow": "outline"},
                    ),
                    rx.avatar(fallback="OK", variant="soft", color_scheme="indigo"),
                    width="100%",
                    padding="1.2em 2.5em",
                    bg="white",
                    border_bottom="1px solid #E2E8F0",
                ),
                
                # Dynamic Content Body
                rx.scroll_area(
                    rx.vstack(
                        # Analytics Dashboard Row
                        rx.grid(
                            stats_widget("Active Projects", State.get_total_tasks.to_string(), "📂", "#4f46e5"),
                            stats_widget("Work Efficiency", f"{State.get_completion_percent}%", "🔥", "#10B981"),
                            stats_widget("Hours Tracked", "124.5", "⏱️", "#F59E0B"),
                            stats_widget("Team Rank", "#4", "🏆", "#8B5CF6"),
                            columns="4",
                            spacing="5",
                            width="100%",
                            padding_bottom="2em",
                        ),
                        
                        rx.hstack(
                            # Sidebar Action: Task Creator
                            rx.vstack(
                                rx.heading("Add New Task", size="5", color="#1A202C"),
                                rx.divider(),
                                rx.vstack(
                                    rx.text("Task Title", font_size="13px", font_weight="600"),
                                    rx.input(
                                        placeholder="e.g. Finish Prototype", 
                                        value=State.task_title, 
                                        on_change=State.update_title, 
                                        width="100%"
                                    ),
                                    spacing="1", width="100%",
                                ),
                                rx.vstack(
                                    rx.text("Context/Notes", font_size="13px", font_weight="600"),
                                    rx.text_area(
                                        placeholder="Detailed description here...", 
                                        value=State.task_desc, 
                                        on_change=State.update_desc, 
                                        width="100%"
                                    ),
                                    spacing="1", width="100%",
                                ),
                                rx.hstack(
                                    rx.select(
                                        ["General", "College", "Work", "Personal"], 
                                        placeholder="Category", 
                                        on_change=State.update_category
                                    ),
                                    rx.select(
                                        ["Low", "Medium", "High"], 
                                        placeholder="Priority", 
                                        on_change=State.update_priority
                                    ),
                                    width="100%",
                                ),
                                rx.button(
                                    "Create Workflow Task", 
                                    on_click=State.create_new_task, 
                                    width="100%", 
                                    color_scheme="indigo", 
                                    size="3",
                                    padding="1.5em",
                                    border_radius="xl",
                                ),
                                bg="white",
                                padding="2.5em",
                                border_radius="28px",
                                width="380px",
                                spacing="5",
                                box_shadow="0 10px 30px rgba(0,0,0,0.04)",
                                border="1px solid #F1F5F9",
                            ),
                            
                            # Content Area: Live Task Feed
                            rx.vstack(
                                rx.hstack(
                                    rx.heading("Current Sprint", size="5", color="#1A202C"),
                                    rx.spacer(),
                                    rx.select(
                                        ["All", "Pending", "In Progress", "Completed"], 
                                        on_change=State.update_filter_status, 
                                        variant="soft"
                                    ),
                                    width="100%",
                                    padding_bottom="1em",
                                ),
                                rx.vstack(
                                    rx.foreach(State.filtered_data, task_item_renderer),
                                    width="100%",
                                    spacing="2",
                                ),
                                width="100%",
                                align_items="start",
                            ),
                            spacing="8",
                            align_items="start",
                            width="100%",
                        ),
                        width="100%",
                        padding="2.5em",
                    ),
                    width="100%",
                ),
                height="100vh",
                width="100%",
                bg="#F8FAFC",
                spacing="0",
            ),
            width="100%",
            spacing="0",
        ),
        width="100%",
        height="100vh",
    )

# --- APP CONFIGURATION ---
app = rx.App(
    theme=rx.theme(
        appearance="light", 
        accent_color="indigo", 
        radius="full"
    )
)
app.add_page(index, title="ZenTask Professional | Workspace")