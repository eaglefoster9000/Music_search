#include <stdio.h>
#include<string.h>

int main()
{
	char str[50];
	printf("Enter the password: ");
	scanf("%s", str);
	int count = 3;
	while(count!= 0)

	
	{	char s [50];
		printf("Enter correct password:");
		scanf("%s",s);
		if (strcmp(str,s) == 0)
		{
			printf("Welcome Mr. Saksham");
			count = 0;
			break;
		}
		count--;
		printf("wrong password,  %d attemps left.", count);
		
	}

}