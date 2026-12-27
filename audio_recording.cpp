#include <iostream>
#include <portaudio.h>
#include <vector>
//Fstream library used for data handling 
#include <fstream>

constexpr int Sample_rate = 48000;
//sample rate is 48000 Hz that means microphone produces 48000 frames per second 
//frames = sample for monoaudio 
//Total frames = Duration(how long the audio is ) * Sample_rate

constexpr int frames_per_buffer = 256;

int main()
{
    std::ofstream file;

    file.open("voltages.json");

    PaStream * stream = nullptr;
    PaError err;
    float SampleBlock [frames_per_buffer];
    

    int duration = 8;
    std::cout<<"Enter the duration of the recording: ";
    std::cin>>duration;
    
    std::vector<float>audio;
    audio.reserve(Sample_rate * duration);
    err = Pa_Initialize();
       if (err !=  paNoError) goto error;

 
  //it opens the default stream and the input we are using so 1 and no output so 0 and no callback function 
  //
    err = Pa_OpenDefaultStream( &stream, 1, 0, paFloat32, Sample_rate, frames_per_buffer, nullptr, nullptr );
        if (err != paNoError) goto error;
        /* -- start stream -- */
err = Pa_StartStream( stream );
if( err != paNoError ) goto error;
printf("Wire on.\n"); fflush(stdout);
     
   //Outer loop goes through or accesses each buffer in the given audio captured by transducer 
   
        for(int i = 0; i<(duration*Sample_rate)/frames_per_buffer; i++)
        {
            err = Pa_ReadStream(stream, SampleBlock, frames_per_buffer);
            if(err) goto error;

            // Inner loop accesses each frame in the given frame; for the given code the default number of frames in a buffer is 256
            for(int j = 0; j<frames_per_buffer ; j++)
            {
                audio.push_back(SampleBlock[j]);
            }
        }



        //Individual frames inside vector 
       file << "{\n";

    file<<"\"Sample Rate\" :";
    file<< Sample_rate;
     file << ",\n";
     file<< "\"Duration\" :";
     file<<duration;
      file << ",\n";
      file <<"\"Channels\" : 1";
       file << ",\n";
       file<<"\"Total Samples\" : ";
       file<<audio.size();
        file << ",\n";
      
file << "\"samples\": [\n";

for (size_t i = 0; i < audio.size(); i++)
{
    file << audio[i];

    if (i + 1 < audio.size())
    {
        file << ",\n";
    }
}

file << "\n]\n";
file << "}\n";
        file.close();
        


    err = Pa_StopStream( stream );
        if( err != paNoError ) goto error;
     
    err = Pa_CloseStream( stream );
if( err != paNoError ) goto error;

    err = Pa_Terminate( );
if( err != paNoError ) goto error;

   
return 0;
//error handling should be after return 0 for this type of syntax.
  error:
        std::cout<<"Portaudio error"<<Pa_GetErrorText(err)<<std::endl;
        return 1;


}
