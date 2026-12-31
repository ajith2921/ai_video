$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
0..11 | ForEach-Object { "file 'shot{0:00}.mp4'" -f $_ } | Set-Content -LiteralPath 'work/sequence.txt' -Encoding ascii
$target="My Jacket, Her Jacket.mp4"
ffmpeg -hide_banner -v warning -y -f concat -safe 0 -i work/sequence.txt -i work/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -b:a 256k -metadata title='My Jacket, Her Jacket' -movflags +faststart -t 25 $target
if ($LASTEXITCODE -ne 0){throw 'Video assembly failed'}
ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,duration,nb_frames,sample_rate,channels:format=size,duration $target
ffmpeg -nostdin -nostats -xerror -hide_banner -i $target -af ebur128=peak=true:framelog=verbose -f null - 2> work/check.log
if ($LASTEXITCODE -ne 0){throw 'Decode check failed'}
Get-Content work/check.log -Tail 18
