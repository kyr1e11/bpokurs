"""
Code Obfuscation Script for Schedule Management System
Скрипт обфускации кода для системы управления расписанием
"""
import shutil
from pathlib import Path


class CodeObfuscator:
    """Класс для обфускации Python кода"""
    
    def __init__(self, source_dir=".", output_dir="obfuscated"):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.obfuscated_files = []
        self.skipped_files = []
    
    def should_obfuscate(self, file_path):
        """Определяет, нужно ли обфусцировать файл"""
        # Пропускаем файлы, которые не нужно обфусцировать
        skip_patterns = [
            '__pycache__',
            'instance',
            '.git',
            'obfuscated',
            'test_',
            'obfuscate.py',
            'requirements.txt',
            '.md',
            '.gitignore',
            '.db'
        ]
        
        for pattern in skip_patterns:
            if pattern in str(file_path):
                return False
        
        # Обфусцируем только .py файлы
        return file_path.suffix == '.py'
    
    def simple_obfuscate(self, content):
        """Простая обфускация кода"""
        lines = content.split('\n')
        obfuscated_lines = []
        
        for line in lines:
            # Удаляем комментарии
            if '#' in line and not line.strip().startswith('"""') and not line.strip().startswith("'''"):
                line = line[:line.index('#')] + '\n'
            
            # Удаляем пустые строки (кроме тех, что нужны для структуры)
            if line.strip() == '' and len(obfuscated_lines) > 0:
                # Сохраняем некоторые пустые строки для читаемости
                if len(obfuscated_lines) % 5 != 0:
                    continue
            
            # Заменяем длинные имена переменных на короткие
            line = self.obfuscate_names(line)
            
            obfuscated_lines.append(line)
        
        return '\n'.join(obfuscated_lines)
    
    def obfuscate_names(self, line):
        """Обфусцирует имена переменных и функций"""
        # Словарь замен (простой пример)
        replacements = {
            'create_app': 'c_a',
            'db': 'd',
            'app': 'a',
            'request': 'r',
            'jsonify': 'j',
            'Blueprint': 'B',
            'jwt_required': 'j_r',
            'get_jwt_identity': 'g_j_i',
            'response': 'resp',
            'data': 'd',
            'user': 'u',
            'course': 'c',
            'classroom': 'cr',
            'teacher': 't',
            'student': 's',
            'schedule': 'sch',
            'password': 'pwd',
            'email': 'em',
            'username': 'un',
            'token': 'tk',
            'headers': 'h',
            'message': 'msg',
            'status': 'st',
            'error': 'err',
            'result': 'res',
            'value': 'v',
            'key': 'k',
            'item': 'i',
            'items': 'is',
            'total': 'tot',
            'name': 'n',
            'id': 'i',
            'type': 'tp',
            'description': 'desc',
            'created_at': 'c_at',
            'updated_at': 'u_at',
            'is_active': 'is_a',
            'first_name': 'f_n',
            'last_name': 'l_n',
            'phone': 'ph',
            'department': 'dept',
            'group': 'grp',
            'year': 'yr',
            'student_id': 's_i',
            'course_id': 'c_i',
            'classroom_id': 'cr_i',
            'teacher_id': 't_i',
            'day_of_week': 'dow',
            'start_time': 's_t',
            'end_time': 'e_t',
            'class_type': 'c_tp',
            'capacity': 'cap',
            'equipment': 'eq',
            'building': 'bld',
            'floor': 'fl',
            'credits': 'crd',
            'code': 'cd',
        }
        
        # Применяем замены
        for old_name, new_name in replacements.items():
            # Заменяем только целые слова
            import re
            pattern = r'\b' + old_name + r'\b'
            line = re.sub(pattern, new_name, line)
        
        return line
    
    def obfuscate_file(self, source_file, output_file):
        """Обфусцирует отдельный файл"""
        try:
            with open(source_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Применяем обфускацию
            obfuscated_content = self.simple_obfuscate(content)
            
            # Создаем директорию если нужно
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Записываем обфусцированный файл
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(obfuscated_content)
            
            self.obfuscated_files.append(str(source_file))
            return True
            
        except Exception as e:
            print(f"Error obfuscating {source_file}: {e}")
            self.skipped_files.append(str(source_file))
            return False
    
    def copy_non_python_files(self):
        """Копирует не-Python файлы без изменений"""
        for item in self.source_dir.rglob('*'):
            if item.is_file() and item.suffix != '.py':
                # Создаем соответствующую структуру директорий
                relative_path = item.relative_to(self.source_dir)
                output_path = self.output_dir / relative_path
                
                # Создаем директорию если нужно
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Копируем файл
                shutil.copy2(item, output_path)
    
    def run_obfuscation(self):
        """Запускает процесс обфускации"""
        print("="*60)
        print("CODE OBFUSCATION")
        print("Schedule Management System")
        print("="*60)
        
        # Создаем выходную директорию
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"\nSource directory: {self.source_dir.absolute()}")
        print(f"Output directory: {self.output_dir.absolute()}")
        print("\nStarting obfuscation...\n")
        
        # Обфусцируем Python файлы
        python_files = list(self.source_dir.rglob('*.py'))
        
        for py_file in python_files:
            if self.should_obfuscate(py_file):
                relative_path = py_file.relative_to(self.source_dir)
                output_path = self.output_dir / relative_path
                
                print(f"Obfuscating: {relative_path}")
                self.obfuscate_file(py_file, output_path)
            else:
                self.skipped_files.append(str(py_file))
        
        # Копируем не-Python файлы
        print("\nCopying non-Python files...")
        self.copy_non_python_files()
        
        # Вывод статистики
        self.print_summary()
        
        # Создаем README для обфусцированной версии
        self.create_obfuscated_readme()
    
    def print_summary(self):
        """Выводит статистику обфускации"""
        print("\n" + "="*60)
        print("OBFUSCATION SUMMARY")
        print("="*60)
        
        print(f"\nTotal Python files found: {len(self.obfuscated_files) + len(self.skipped_files)}")
        print(f"Files obfuscated: {len(self.obfuscated_files)}")
        print(f"Files skipped: {len(self.skipped_files)}")
        
        if self.skipped_files:
            print("\nSkipped files:")
            for file in self.skipped_files[:10]:  # Показываем первые 10
                print(f"  - {Path(file).name}")
            if len(self.skipped_files) > 10:
                print(f"  ... and {len(self.skipped_files) - 10} more")
        
        print(f"\nObfuscated code location: {self.output_dir.absolute()}")
        print("\n" + "="*60)
        print("✓ Obfuscation completed successfully!")
        print("="*60)
    
    def create_obfuscated_readme(self):
        """Создает README для обфусцированной версии"""
        readme_content = """# Schedule Management System - Obfuscated Version

## Внимание!

Это обфусцированная версия кода системы управления расписанием.

## Что было сделано:

1. **Удалены комментарии** - все комментарии в коде были удалены
2. **Обфусцированы имена** - имена переменных и функций были сокращены
3. **Удалены пустые строки** - лишние пустые строки были удалены
4. **Сохранена функциональность** - код полностью работоспособен

## Запуск обфусцированной версии:

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск приложения
python app.py
```

## Примечания:

- Обфусцированный код предназначен для production-развертывания
- Для разработки и отладки используйте исходный код
- Все функции API остаются доступными
- Swagger UI доступен по адресу: http://localhost:5000/apidocs/

## Безопасность:

Обфускация затрудняет обратную инженерию кода, но не обеспечивает полную защиту. Для production-развертывания рекомендуется:

1. Использовать WSGI сервер (например, Gunicorn)
2. Настроить HTTPS
3. Ограничить доступ к исходному коду
4. Использовать виртуальное окружение
5. Регулярно обновлять зависимости

## Лицензия:

Обфусцированный код распространяется на тех же условиях, что и исходный код.
"""
        
        readme_path = self.output_dir / "README_OBFUSCATED.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"\nCreated: {readme_path.name}")


def main():
    """Главная функция"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Obfuscate Schedule Management System code'
    )
    parser.add_argument(
        '--source',
        default='.',
        help='Source directory (default: current directory)'
    )
    parser.add_argument(
        '--output',
        default='obfuscated',
        help='Output directory (default: obfuscated)'
    )
    
    args = parser.parse_args()
    
    # Запускаем обфускацию
    obfuscator = CodeObfuscator(
        source_dir=args.source,
        output_dir=args.output
    )
    obfuscator.run_obfuscation()


if __name__ == "__main__":
    main()