from svn_gui import SVNToolGUI
from svn_tool import SVNTool
class App:
    def __init__(self):
        self.gui = SVNToolGUI()
        self.tool = SVNTool()
    def run(self):
        """运行应用"""
        self.gui.run()

if __name__ == "__main__":
    app = App()
    app.run()
    