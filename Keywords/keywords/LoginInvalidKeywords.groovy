package keywords

import static com.kms.katalon.core.testobject.ObjectRepository.findTestObject
import com.kms.katalon.core.annotation.Keyword
import com.kms.katalon.core.webui.keyword.WebUiBuiltInKeywords as WebUI
import internal.GlobalVariable as GlobalVariable

public class LoginInvalidKeywords {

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
        WebUI.setText(findTestObject('Login/Textfield_Login'), "wrong@email.com")
    }
    @Keyword
    def step4_setText_Textfield_Password() {
        WebUI.setText(findTestObject('Login/Textfield_Password'), "wrongpassword")
    }
    @Keyword
    def step5_click_btn_submit() {
        WebUI.click(findTestObject('Login/btn_submit'))
    }
    @Keyword
    def step6_verify_Textfield_Login() {
        WebUI.verifyElementPresent(findTestObject('Login/Textfield_Login'), 5)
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
        step6_verify_Textfield_Login()
        closeBrowser()
    }
}
