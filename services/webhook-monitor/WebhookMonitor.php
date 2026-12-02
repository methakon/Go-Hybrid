<?php

namespace App\Services;

use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Http;

class WebhookMonitor
{
    protected $serviceName;
    protected $startTime;

    public function __construct($serviceName = 'Generic')
    {
        $this->serviceName = $serviceName;
        $this->startTime = microtime(true);
    }

    public static function start($serviceName)
    {
        $instance = new self($serviceName);
        $instance->logRequest();
        return $instance;
    }

    public function logRequest()
    {
        $payload = request()->all();
        $headers = request()->headers->all();

        Log::info("WebhookWatch [{$this->serviceName}] - Incoming Request", [
            'url' => request()->fullUrl(),
            'method' => request()->method(),
            'payload' => $payload,
            'headers' => $headers,
        ]);
    }

    public function catchFailure(\Throwable $e)
    {
        $duration = microtime(true) - $this->startTime;

        Log::error("WebhookWatch [{$this->serviceName}] - FAILURE", [
            'message' => $e->getMessage(),
            'file' => $e->getFile(),
            'line' => $e->getLine(),
            'trace' => $e->getTraceAsString(),
            'duration_sec' => $duration,
        ]);

        $this->sendAlert($e->getMessage());
    }

    public function success()
    {
        $duration = microtime(true) - $this->startTime;
        Log::info("WebhookWatch [{$this->serviceName}] - SUCCESS", [
            'duration_sec' => $duration,
        ]);
    }

    protected function sendAlert($errorMessage)
    {
        $telegramToken = env('WEBHOOKWATCH_TELEGRAM_TOKEN');
        $chatId = env('WEBHOOKWATCH_CHAT_ID');

        if ($telegramToken && $chatId) {
            Http::post("https://api.telegram.org/bot{$telegramToken}/sendMessage", [
                'chat_id' => $chat_id,
                'text' => "⚠️ WebhookWatch Alert [{$this->serviceName}] ⚠️\n\nError: {$errorMessage}\nURL: " . request()->fullUrl(),
            ]);
        }
    }
}
