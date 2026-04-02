"""
Security Tests for Schedule Management System
Тесты безопасности для системы управления расписанием
"""
import requests
import json

BASE_URL = "http://localhost:5000"


class SecurityTester:
    """Класс для тестирования безопасности"""
    
    def __init__(self):
        self.token = None
        self.test_results = []
    
    def print_result(self, test_name, passed, details=""):
        """Вывод результата теста"""
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"\n{status}: {test_name}")
        if details:
            print(f"  Details: {details}")
        self.test_results.append({
            'test': test_name,
            'passed': passed,
            'details': details
        })
    
    def test_sql_injection(self):
        """Тест на SQL инъекции"""
        print("\n" + "="*60)
        print("SQL Injection Tests")
        print("="*60)
        
        # Тест 1: SQL инъекция в login
        malicious_payloads = [
            "' OR '1'='1",
            "admin'--",
            "' UNION SELECT * FROM users--",
            "'; DROP TABLE users;--"
        ]
        
        for payload in malicious_payloads:
            response = requests.post(f"{BASE_URL}/api/auth/login", json={
                'username': payload,
                'password': 'test'
            })
            
            # Должен вернуть 401 (неверные данные), а не 500 (ошибка сервера)
            if response.status_code == 500:
                self.print_result(
                    f"SQL Injection in login with payload: {payload[:20]}...",
                    False,
                    "Server returned 500 error - potential SQL injection vulnerability"
                )
            elif response.status_code == 401:
                self.print_result(
                    f"SQL Injection in login with payload: {payload[:20]}...",
                    True,
                    "Server correctly rejected malicious input"
                )
        
        # Тест 2: SQL инъекция в GET параметры
        response = requests.get(f"{BASE_URL}/api/courses/1' OR '1'='1")
        if response.status_code == 500:
            self.print_result("SQL Injection in GET parameters", False)
        else:
            self.print_result("SQL Injection in GET parameters", True)
    
    def test_xss_attacks(self):
        """Тест на XSS атаки"""
        print("\n" + "="*60)
        print("XSS (Cross-Site Scripting) Tests")
        print("="*60)
        
        # Сначала получаем токен
        self.register_and_login()
        
        if not self.token:
            print("Skipping XSS tests - no token available")
            return
        
        headers = {"Authorization": f"Bearer {self.token}"}
        
        # XSS payloads
        xss_payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "javascript:alert('XSS')",
            "<svg onload=alert('XSS')>",
            "'><script>alert('XSS')</script>"
        ]
        
        for payload in xss_payloads:
            # Тест в создании курса
            response = requests.post(
                f"{BASE_URL}/api/courses",
                json={
                    'name': payload,
                    'code': f"TEST{len(payload)}"
                },
                headers=headers
            )
            
            if response.status_code == 201:
                # Проверяем, не вернулся ли payload в ответе без экранирования
                response_text = json.dumps(response.json())
                if payload in response_text and "<script>" in response_text:
                    self.print_result(
                        f"XSS in course name: {payload[:30]}...",
                        False,
                        "XSS payload returned in response without escaping"
                    )
                else:
                    self.print_result(
                        f"XSS in course name: {payload[:30]}...",
                        True,
                        "XSS payload properly escaped or sanitized"
                    )
    
    def test_authentication_bypass(self):
        """Тест на обход аутентификации"""
        print("\n" + "="*60)
        print("Authentication Bypass Tests")
        print("="*60)
        
        # Тест 1: Доступ к защищенному эндпоинту без токена
        protected_endpoints = [
            "/api/courses",
            "/api/classrooms",
            "/api/teachers",
            "/api/students",
            "/api/classes"
        ]
        
        for endpoint in protected_endpoints:
            response = requests.post(f"{BASE_URL}{endpoint}", json={})
            if response.status_code == 401:
                self.print_result(f"Protected endpoint {endpoint} without token", True)
            else:
                self.print_result(
                    f"Protected endpoint {endpoint} without token",
                    False,
                    f"Expected 401, got {response.status_code}"
                )
        
        # Тест 2: Недействительный токен
        invalid_tokens = [
            "",
            "invalid_token",
            "Bearer invalid_token",
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid"
        ]
        
        for token in invalid_tokens:
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.post(f"{BASE_URL}/api/courses", json={}, headers=headers)
            if response.status_code == 401:
                self.print_result(f"Invalid token: {token[:20]}...", True)
            else:
                self.print_result(
                    f"Invalid token: {token[:20]}...",
                    False,
                    f"Expected 401, got {response.status_code}"
                )
    
    def test_input_validation(self):
        """Тест валидации входных данных"""
        print("\n" + "="*60)
        print("Input Validation Tests")
        print("="*60)
        
        # Тест 1: Отсутствие обязательных полей
        response = requests.post(f"{BASE_URL}/api/auth/register", json={})
        if response.status_code == 400:
            self.print_result("Missing required fields validation", True)
        else:
            self.print_result("Missing required fields validation", False)
        
        # Тест 2: Неверные типы данных
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            'username': 123,
            'email': 'not-an-email',
            'password': 123
        })
        if response.status_code == 400:
            self.print_result("Invalid data types validation", True)
        else:
            self.print_result("Invalid data types validation", False)
        
        # Тест 3: Слишком длинные строки
        long_string = "a" * 10000
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            'username': long_string,
            'email': f"{long_string}@test.com",
            'password': 'test123'
        })
        if response.status_code == 400:
            self.print_result("Long string validation", True)
        else:
            self.print_result("Long string validation", False)
    
    def test_rate_limiting(self):
        """Тест ограничения частоты запросов"""
        print("\n" + "="*60)
        print("Rate Limiting Tests")
        print("="*60)
        
        # Отправляем много запросов подряд
        responses = []
        for i in range(20):
            response = requests.get(f"{BASE_URL}/api/courses")
            responses.append(response.status_code)
        
        # Проверяем, есть ли 429 (Too Many Requests)
        if 429 in responses:
            self.print_result("Rate limiting implemented", True)
        else:
            self.print_result(
                "Rate limiting implemented",
                False,
                "No rate limiting detected (20 requests without 429)"
            )
    
    def test_sensitive_data_exposure(self):
        """Тест на утечку чувствительных данных"""
        print("\n" + "="*60)
        print("Sensitive Data Exposure Tests")
        print("="*60)
        
        # Тест 1: Проверка, не возвращается ли пароль в ответе
        self.register_and_login()
        
        if self.token:
            headers = {"Authorization": f"Bearer {self.token}"}
            response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
            
            if response.status_code == 200:
                user_data = json.dumps(response.json())
                if 'password' in user_data.lower():
                    self.print_result("Password in response", False)
                else:
                    self.print_result("Password not in response", True)
        
        # Тест 2: Проверка ошибок сервера
        response = requests.get(f"{BASE_URL}/api/courses/999999")
        if response.status_code == 404:
            self.print_result("Proper 404 error handling", True)
        else:
            self.print_result("Proper 404 error handling", False)
    
    def test_cors_configuration(self):
        """Тест конфигурации CORS"""
        print("\n" + "="*60)
        print("CORS Configuration Tests")
        print("="*60)
        
        # Тест CORS заголовков
        response = requests.options(
            f"{BASE_URL}/api/courses",
            headers={
                'Origin': 'http://malicious-site.com',
                'Access-Control-Request-Method': 'POST'
            }
        )
        
        cors_headers = response.headers
        
        # Проверяем, не разрешен ли любой источник
        if 'Access-Control-Allow-Origin' in cors_headers:
            allowed_origin = cors_headers['Access-Control-Allow-Origin']
            if allowed_origin == '*':
                self.print_result(
                    "CORS configuration",
                    False,
                    "CORS allows all origins (*) - potential security risk"
                )
            else:
                self.print_result("CORS configuration", True)
        else:
            self.print_result("CORS configuration", True)
    
    def register_and_login(self):
        """Регистрация и вход для получения токена"""
        try:
            # Регистрация
            register_data = {
                'username': 'security_test_user',
                'email': 'security_test@example.com',
                'password': 'test123'
            }
            requests.post(f"{BASE_URL}/api/auth/register", json=register_data)
            
            # Вход
            login_data = {
                'username': 'security_test_user',
                'password': 'test123'
            }
            response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
            
            if response.status_code == 200:
                self.token = response.json()['access_token']
                return True
        except(requests.exceptions.RequestException, json.JSONDecodeError, KeyError):
            pass
        return False
    
    def run_all_tests(self):
        """Запуск всех тестов безопасности"""
        print("\n" + "="*60)
        print("SECURITY TESTING SUITE")
        print("Schedule Management System")
        print("="*60)
        
        try:
            # Проверка доступности сервера
            response = requests.get(f"{BASE_URL}/health")
            if response.status_code != 200:
                print("\nERROR: Server is not available!")
                print("Please start the server with: python app.py")
                return False
            
            print("\nServer is available. Starting security tests...\n")
            
            # Запуск тестов
            self.test_sql_injection()
            self.test_xss_attacks()
            self.test_authentication_bypass()
            self.test_input_validation()
            self.test_rate_limiting()
            self.test_sensitive_data_exposure()
            self.test_cors_configuration()
            
            # Итоговый отчет
            self.print_summary()
            
        except requests.exceptions.ConnectionError:
            print("\nERROR: Could not connect to the server!")
            print("Please make sure the application is running on http://localhost:5000")
        
        return True
    
    def print_summary(self):
        """Вывод итогового отчета"""
        print("\n" + "="*60)
        print("SECURITY TEST SUMMARY")
        print("="*60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for test in self.test_results if test['passed'])
        failed_tests = total_tests - passed_tests
        
        print(f"\nTotal Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✓")
        print(f"Failed: {failed_tests} ✗")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        if failed_tests > 0:
            print("\nFailed Tests:")
            for test in self.test_results:
                if not test['passed']:
                    print(f"  ✗ {test['test']}")
                    if test['details']:
                        print(f"    {test['details']}")
        
        print("\n" + "="*60)
        
        if failed_tests == 0:
            print("✓ All security tests passed!")
        else:
            print(f"✗ {failed_tests} security test(s) failed. Review needed.")
        print("="*60)


if __name__ == "__main__":
    tester = SecurityTester()
    tester.run_all_tests()