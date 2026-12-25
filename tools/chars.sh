python3 blender/runners.py 2>&1 | grep -vE "^(Fra|Saved|Time| Time|$)" | tail -20
cd /tmp && ffmpeg -loglevel error -y -i f_front.png -i f_back.png -i f_head.png -i m_front.png -i m_back.png -i m_head.png -filter_complex "[0][1][2][3][4][5]hstack=6" -update 1 chars.png
