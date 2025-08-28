import yt_dlp
import pandas as pd
import streamlit as st
import re

# Streamlit UI
st.title('YouTube Channel Scraper')
channel_url = st.text_input('Enter YouTube URL:')


channel_pattern = r"(?:https?://)?(?:www\.)?(?:youtube\.com/(?:channel|playlist|user|@[^/]+)(?:/streams|/videos)?|youtu\.be/)[\w-]+"

if st.button('Scrape'):
    match = re.match(channel_pattern, channel_url)
    if not match:
        st.error('Please enter a valid YouTube channel, playlist, or streams URL.')
    else:
        ydl_opts = {
            'quiet': True,
            'format': 'best',
            'extract_flat': False,
            'playlistend': 50,  # Limit to first 50 videos (adjust as needed)
        }
        
        # Fetch video data
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                info = ydl.extract_info(channel_url, download=False)
                videos = []
                for entry in info.get('entries', []):
                    title = entry.get('title', 'Unknown')
                    url = f"https://www.youtube.com/watch?v={entry.get('id', 'Unknown')}"
                    views = entry.get('view_count', 'Unknown') or 'Unknown'
                    upload_date = entry.get('upload_date', 'Unknown')
                    duration = entry.get('duration', 'Unknown')
                    
                    # Format upload date (YYYYMMDD to readable format)
                    if upload_date != 'Unknown':
                        upload_date = f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:]}"
                    else:
                        upload_date = 'Not Available'
                    
                    # Format duration to HH:MM:SS
                    if duration != 'Unknown':
                        hours = duration // 3600
                        minutes = (duration % 3600) // 60
                        seconds = duration % 60
                        duration = f"{hours:02}:{minutes:02}:{seconds:02}"
                    else:
                        duration = 'Live or Not Available'
                    
                    # Add to video list
                    videos.append([title, url, views, upload_date, duration])
                
                # Create DataFrame
                df = pd.DataFrame(videos, columns=['Title', 'URL', 'Views', 'Upload Date', 'Screen Time'])
                st.dataframe(df)
                
                # Save data to CSV
                output_file = 'youtube_channel_videos.csv'
                df.to_csv(output_file, index=False)
                st.success(f'Data saved to {output_file} successfully.')
                
                # Add download button
                with open(output_file, 'rb') as f:
                    st.download_button(label='Download CSV', data=f, file_name=output_file, mime='text/csv')
            except Exception as e:
                st.error(f'Error extracting data: {e}')
