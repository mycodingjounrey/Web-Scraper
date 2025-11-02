from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
import time
import json
import datetime

class TikTokContinuousScraper:
    def __init__(self):
        service = Service(ChromeDriverManager().install())
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        self.driver = webdriver.Chrome(service=service, options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        self.wait = WebDriverWait(self.driver, 15)
        self.red_flags = ["hurt myself", "kill myself", "suicide", "self harm", 
                         "bullying", "hate you", "want to die", "depressed"]
        self.found_content = []
        self.scan_count = 0
    
    def wait_for_videos(self):
        """Wait for videos to load properly"""
        try:
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-e2e="recommend-list-item-container"]')))
            print("✅ Videos loaded")
            return True
        except:
            print("❌ No videos found")
            return False
    
    def scroll_feed(self, scrolls=3):
        """Scroll through TikTok feed with better interaction"""
        for i in range(scrolls):
            # Scroll slowly to trigger video load
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.8);")
            time.sleep(1)
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            print(f"📜 Scrolled {i+1}/{scrolls} - Scan #{self.scan_count}")
            time.sleep(3)  # Wait for content to load
    
    def interact_with_videos(self):
        """Actually interact with videos to load comments"""
        try:
            # Find video elements - use multiple selectors
            videos = self.driver.find_elements(By.CSS_SELECTOR, 'div[class*="video-feed-item"], [data-e2e="recommend-list-item-container"]')
            print(f"🎥 Found {len(videos)} video containers")
            
            if not videos:
                print("❌ No video containers found")
                return
            
            for i, video in enumerate(videos[:3]):  # Try first 3 videos
                try:
                    print(f"🔄 Interacting with video {i+1}...")
                    
                    # Scroll video into view
                    self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", video)
                    time.sleep(2)
                    
                    # Try to find and click comment button with multiple selectors
                    comment_selectors = [
                        '[data-e2e="browse-comment-icon"]',
                        'svg[width="16"][height="16"]',  # Comment icon
                        'div[class*="comment-icon"]',
                        'button[class*="comment"]'
                    ]
                    
                    comment_found = False
                    for selector in comment_selectors:
                        try:
                            comment_btn = video.find_element(By.CSS_SELECTOR, selector)
                            self.driver.execute_script("arguments[0].click();", comment_btn)
                            print(f"💬 Clicked comment button on video {i+1}")
                            time.sleep(3)
                            comment_found = True
                            break
                        except:
                            continue
                    
                    if not comment_found:
                        print(f"❌ Could not find comment button on video {i+1}")
                        continue
                    
                    # Now extract comments
                    self.extract_comments_from_current_video()
                    
                    # Go back to main feed
                    self.driver.back()
                    time.sleep(3)
                    
                except Exception as e:
                    print(f"❌ Error with video {i+1}: {e}")
                    continue
                    
        except Exception as e:
            print(f"💥 Error interacting with videos: {e}")
    
    def extract_comments_from_current_video(self):
        """Extract comments from currently open video"""
        try:
            # Wait for comments to load
            time.sleep(3)
            
            # Scroll comments section
            comments_container = self.driver.find_element(By.CSS_SELECTOR, 'div[class*="comment-list"]')
            for _ in range(3):
                self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", comments_container)
                time.sleep(2)
            
            # Find comments
            comments = self.driver.find_elements(By.CSS_SELECTOR, 'div[class*="comment-item"]')
            print(f"📝 Found {len(comments)} comments")
            
            for comment in comments[:10]:  # Check first 10 comments
                try:
                    text_element = comment.find_element(By.CSS_SELECTOR, 'span[class*="comment-text"], p, div[class*="text"]')
                    text = text_element.text
                    
                    if text and any(flag in text.lower() for flag in self.red_flags):
                        self.found_content.append({
                            'type': 'COMMENT',
                            'text': text,
                            'url': self.driver.current_url,
                            'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        })
                        print(f"🚨 FLAGGED COMMENT: {text[:100]}...")
                except:
                    continue
                    
        except Exception as e:
            print(f"⚠️ Couldn't extract comments: {e}")
    
    def save_results(self):
        with open('flagged_content.json', 'w', encoding='utf-8') as f:
            json.dump(self.found_content, f, indent=2)
        print(f"💾 Saved {len(self.found_content)} flagged items")
    
    def refresh_page(self):
        print("🔄 Refreshing page...")
        self.driver.get("https://www.tiktok.com")
        time.sleep(5)
        self.wait_for_videos()
    
    def run_continuous(self, hours=24):
        start_time = time.time()
        end_time = start_time + (hours * 3600)
        
        print(f"🚀 Starting 24-HOUR CONTINUOUS SCANNER!")
        
        try:
            self.driver.get("https://www.tiktok.com")
            time.sleep(5)
            self.wait_for_videos()
            
            while time.time() < end_time:
                self.scan_count += 1
                current_time = datetime.datetime.now().strftime('%H:%M:%S')
                
                print(f"\n{'='*50}")
                print(f"🔄 SCAN #{self.scan_count} | Time: {current_time}")
                print(f"{'='*50}")
                
                self.scroll_feed(scrolls=2)
                self.interact_with_videos()  # This now actually opens comments!
                
                if self.scan_count % 5 == 0:
                    self.save_results()
                
                self.refresh_page()
                time.sleep(10)
            
            print(f"\n🎉 SCAN COMPLETE!")
            
        except KeyboardInterrupt:
            print(f"\n⏹️  MANUALLY STOPPED")
            
        finally:
            self.save_results()
            self.driver.quit()

if __name__ == "__main__":
    scraper = TikTokContinuousScraper()
    scraper.run_continuous(hours=1)  # Test with 1 hour first