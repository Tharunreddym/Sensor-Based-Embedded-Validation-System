/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Sensor Validation System - AHT30 + UART + LED
  ******************************************************************************
  */
/* USER CODE END Header */

/* Includes ------------------------------------------------------------------*/
#include "main.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include <string.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
/* USER CODE END Includes */

/* Private variables ---------------------------------------------------------*/
I2C_HandleTypeDef hi2c1;
UART_HandleTypeDef huart2;

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
static void MX_GPIO_Init(void);
static void MX_I2C1_Init(void);
static void MX_USART2_UART_Init(void);

/* USER CODE BEGIN PFP */
void UART_Print(char *message);
uint8_t AHT30_Init(void);
uint8_t AHT30_Read(float *temperature, float *humidity);
/* USER CODE END PFP */

/* USER CODE BEGIN 0 */

void UART_Print(char *message)
{
  HAL_UART_Transmit(&huart2, (uint8_t*)message, strlen(message), HAL_MAX_DELAY);
}

uint8_t AHT30_Init(void)
{
  uint8_t init_cmd[3] = {0xBE, 0x08, 0x00};

  if (HAL_I2C_Master_Transmit(&hi2c1, (0x38 << 1), init_cmd, 3, 1000) != HAL_OK)
  {
    return 0;
  }

  HAL_Delay(20);
  return 1;
}

uint8_t AHT30_Read(float *temperature, float *humidity)
{
  uint8_t cmd[3] = {0xAC, 0x33, 0x00};
  uint8_t data[6];

  /* Send measurement command */
  if (HAL_I2C_Master_Transmit(&hi2c1, (0x38 << 1), cmd, 3, 1000) != HAL_OK)
  {
    return 0;
  }

  HAL_Delay(100);

  /* Read 6 bytes from sensor */
  if (HAL_I2C_Master_Receive(&hi2c1, (0x38 << 1), data, 6, 1000) != HAL_OK)
  {
    return 0;
  }

  /* Check busy bit */
  if (data[0] & 0x80)
  {
    return 0;
  }

  uint32_t rawHumidity = ((uint32_t)data[1] << 12) |
                         ((uint32_t)data[2] << 4) |
                         ((uint32_t)data[3] >> 4);

  uint32_t rawTemperature = (((uint32_t)data[3] & 0x0F) << 16) |
                            ((uint32_t)data[4] << 8) |
                            data[5];

  *humidity = ((float)rawHumidity / 1048576.0f) * 100.0f;
  *temperature = (((float)rawTemperature / 1048576.0f) * 200.0f) - 50.0f;

  return 1;
}

/* USER CODE END 0 */

int main(void)
{
  HAL_Init();

  SystemClock_Config();

  MX_GPIO_Init();
  MX_I2C1_Init();
  MX_USART2_UART_Init();

  /* USER CODE BEGIN 2 */

  UART_Print("\r\nSensor Validation System Started\r\n");

  if (HAL_I2C_IsDeviceReady(&hi2c1, (0x38 << 1), 3, 1000) == HAL_OK)
  {
    UART_Print("[TC_01 PASS] AHT30 detected at I2C address 0x38\r\n");
  }
  else
  {
    UART_Print("[TC_01 FAIL] AHT30 not detected at I2C address 0x38\r\n");
  }

  if (AHT30_Init())
  {
    UART_Print("[TC_02 PASS] AHT30 initialization successful\r\n");
  }
  else
  {
    UART_Print("[TC_02 FAIL] AHT30 initialization failed\r\n");
  }

  UART_Print("Starting temperature and humidity readings...\r\n\r\n");

  /* USER CODE END 2 */

  while (1)
  {
    float temperature = 0.0f;
    float humidity = 0.0f;
    char msg[120];

    if (AHT30_Read(&temperature, &humidity))
    {
      int32_t temp100 = (int32_t)(temperature * 100.0f);
      int32_t hum100  = (int32_t)(humidity * 100.0f);

      if (temp100 < 0)
      {
        sprintf(msg, "Temperature: -%ld.%02ld C | Humidity: %ld.%02ld %%\r\n",
                labs(temp100) / 100,
                labs(temp100) % 100,
                hum100 / 100,
                hum100 % 100);
      }
      else
      {
        sprintf(msg, "Temperature: %ld.%02ld C | Humidity: %ld.%02ld %%\r\n",
                temp100 / 100,
                temp100 % 100,
                hum100 / 100,
                hum100 % 100);
      }

      UART_Print(msg);

      if (temperature >= -40.0f && temperature <= 85.0f &&
          humidity >= 0.0f && humidity <= 100.0f)
      {
    	  UART_Print("[TC_03 PASS] Temperature reading valid\r\n");
    	  UART_Print("[TC_04 PASS] Humidity reading valid\r\n");
    	  UART_Print("[TC_05 PASS] Sensor data within valid operating range\r\n\r\n");
      }
      else
      {
    	UART_Print("[TC_05 FAIL] Sensor data out of valid operating range\r\n\r\n");
      }
    }
    else
    {
    	UART_Print("[TC_06 FAIL] AHT30 read failed or sensor timeout detected\r\n\r\n");
    }

    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_5);
    HAL_Delay(2000);
  }
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  __HAL_RCC_PWR_CLK_ENABLE();
  __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE2);

  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSI;
  RCC_OscInitStruct.HSIState = RCC_HSI_ON;
  RCC_OscInitStruct.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;

  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSI;
  RCC_OscInitStruct.PLL.PLLM = 16;
  RCC_OscInitStruct.PLL.PLLN = 336;
  RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV4;
  RCC_OscInitStruct.PLL.PLLQ = 7;

  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK |
                                RCC_CLOCKTYPE_SYSCLK |
                                RCC_CLOCKTYPE_PCLK1 |
                                RCC_CLOCKTYPE_PCLK2;

  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_2) != HAL_OK)
  {
    Error_Handler();
  }
}

/**
  * @brief I2C1 Initialization Function
  * @param None
  * @retval None
  */
static void MX_I2C1_Init(void)
{
  hi2c1.Instance = I2C1;
  hi2c1.Init.ClockSpeed = 100000;
  hi2c1.Init.DutyCycle = I2C_DUTYCYCLE_2;
  hi2c1.Init.OwnAddress1 = 0;
  hi2c1.Init.AddressingMode = I2C_ADDRESSINGMODE_7BIT;
  hi2c1.Init.DualAddressMode = I2C_DUALADDRESS_DISABLE;
  hi2c1.Init.OwnAddress2 = 0;
  hi2c1.Init.GeneralCallMode = I2C_GENERALCALL_DISABLE;
  hi2c1.Init.NoStretchMode = I2C_NOSTRETCH_DISABLE;

  if (HAL_I2C_Init(&hi2c1) != HAL_OK)
  {
    Error_Handler();
  }
}

/**
  * @brief USART2 Initialization Function
  * @param None
  * @retval None
  */
static void MX_USART2_UART_Init(void)
{
  huart2.Instance = USART2;
  huart2.Init.BaudRate = 115200;
  huart2.Init.WordLength = UART_WORDLENGTH_8B;
  huart2.Init.StopBits = UART_STOPBITS_1;
  huart2.Init.Parity = UART_PARITY_NONE;
  huart2.Init.Mode = UART_MODE_TX_RX;
  huart2.Init.HwFlowCtl = UART_HWCONTROL_NONE;
  huart2.Init.OverSampling = UART_OVERSAMPLING_16;

  if (HAL_UART_Init(&huart2) != HAL_OK)
  {
    Error_Handler();
  }
}

/**
  * @brief GPIO Initialization Function
  * @param None
  * @retval None
  */
static void MX_GPIO_Init(void)
{
  GPIO_InitTypeDef GPIO_InitStruct = {0};

  __HAL_RCC_GPIOC_CLK_ENABLE();
  __HAL_RCC_GPIOH_CLK_ENABLE();
  __HAL_RCC_GPIOA_CLK_ENABLE();
  __HAL_RCC_GPIOB_CLK_ENABLE();

  HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_RESET);

  GPIO_InitStruct.Pin = GPIO_PIN_5;
  GPIO_InitStruct.Mode = GPIO_MODE_OUTPUT_PP;
  GPIO_InitStruct.Pull = GPIO_NOPULL;
  GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
  HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
}

/**
  * @brief Error Handler
  * @retval None
  */
void Error_Handler(void)
{
  __disable_irq();

  while (1)
  {
    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_5);
    HAL_Delay(100);
  }
}

#ifdef USE_FULL_ASSERT
void assert_failed(uint8_t *file, uint32_t line)
{
}
#endif
