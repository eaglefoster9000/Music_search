#include <iostream>
#include <portaudio.h>
#include <vector>

constexpr int Sample_rate = 48000;
constexpr int frames_per_buffer = 256;

int main()
{
    PaStream * stream = nullptr;
    PaError err;
    float SampleBlock [frames_per_buffer];
    

    int duration = 8;
    std::cout<<"Enter the duration of the recording: ";
    std::cin>>duration;
    
    std::vector<float>audio(Sample_rate * duration);

    err = Pa_Initialize();
       if (err !=  paNoError) goto error;

 
  //it opens the default stream and the input we are using so 1 and no output so 0 and no callback function 
  //
    err = Pa_OpenDefaultStream( &stream, 1, 0, paFloat32, Sample_rate, frames_per_buffer, nullptr, nullptr );
        if (err != paNoError) goto error;
        /* -- start stream -- */
err = Pa_StartStream( stream );
if( err != paNoError ) goto error;
printf("Wire on. Will run one minute.\n"); fflush(stdout);
     
   
        for(int i = 0; i<(duration*Sample_rate)/frames_per_buffer; i++)
        {
            err = Pa_ReadStream(stream, SampleBlock, frames_per_buffer);
            if(err) goto error;
            for(int j = 0; j<frames_per_buffer ; j++)
            {
                audio.push_back(SampleBlock[j]);
            }
        }
        for(int i = 0; i< audio.size(); i++)
        {
            std::cout<<audio[i]<<std::endl;
        }



    err = Pa_StopStream( stream );
        if( err != paNoError ) goto error;
     
    err = Pa_CloseStream( stream );
if( err != paNoError ) goto error;

    err = Pa_Terminate( );
if( err != paNoError ) goto error;

    
   
return 0;
  error:
        std::cout<<"Portaudio error"<<Pa_GetErrorText(err)<<std::endl;
        return 1;
}
