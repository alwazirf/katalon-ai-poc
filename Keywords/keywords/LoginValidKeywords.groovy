package keywords

import static com.kms.katalon.core.testobject.ObjectRepository.findTestObject
import com.kms.katalon.core.annotation.Keyword
import com.kms.katalon.core.webui.keyword.WebUiBuiltInKeywords as WebUI
import internal.GlobalVariable as GlobalVariable

public class LoginValidKeywords {

    @Keyword
    def openBrowser() {
        WebUI.openBrowser(GlobalVariable.Url)
    }
    @Keyword
    def maximizeWindow() {
        WebUI.maximizeWindow()
    }
    @Keyword
    def step3_setText_Textfield_Login() {
        WebUI.setText(findTestObject('Login/Textfield_Login'), GlobalVariable.Username)
    }
    @Keyword
    def step4_setText_Textfield_Password() {
        WebUI.setText(findTestObject('Login/Textfield_Password'), GlobalVariable.Password)
    }
    @Keyword
    def step5_click_btn_submit() {
        WebUI.click(findTestObject('Login/btn_submit'))
    }
    @Keyword
    def closeBrowser() {
        WebUI.closeBrowser()
    }

    @Keyword
    def doAll() {
        openBrowser()
        maximizeWindow()
        step3_setText_Textfield_Login()
        step4_setText_Textfield_Password()
        step5_click_btn_submit()
        closeBrowser()
    }
}
